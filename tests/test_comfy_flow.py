import json
import os

import pytest

import comfyui_api
import workflow_runner

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_workflows_contain_the_nodes_the_runner_edits():
    txt = json.load(open(os.path.join(ROOT, "workflows", "txt2img_api.json"), encoding="utf-8"))
    img = json.load(open(os.path.join(ROOT, "workflows", "img2img_api.json"), encoding="utf-8"))
    assert txt["6"]["class_type"] == "CLIPTextEncode"
    assert txt["7"]["class_type"] == "CLIPTextEncode"
    assert "seed" in txt["3"]["inputs"]
    assert txt["93"]["class_type"] == "SaveImage"
    assert img["1"]["class_type"] == "LoadImage"
    assert "value" in img["115"]["inputs"]
    assert img["123"]["class_type"] == "SaveImage"


def test_check_connection_true_when_server_up(comfy):
    assert comfyui_api.check_connection() is True


def test_check_connection_false_when_nothing_listens(monkeypatch):
    monkeypatch.setattr(comfyui_api, "COMFYUI_URL", "http://127.0.0.1:9")
    assert comfyui_api.check_connection() is False


def test_txt2img_sends_prompts_and_saves_file(comfy, tmp_path):
    path = workflow_runner.run_txt2img("a red fox", "blurry", "7")
    sent = comfy.queued[0]
    assert sent["6"]["inputs"]["text"] == "a red fox"
    assert sent["7"]["inputs"]["text"] == "blurry"
    assert isinstance(sent["3"]["inputs"]["seed"], int)
    assert os.path.dirname(path) == str(tmp_path)
    assert os.path.basename(path) == "row7_txt2img_node93_00001_.png"
    assert open(path, "rb").read() == b"\x89PNG-fake-bytes"


def test_face_detailer_uploads_input_and_saves_final(comfy, tmp_path):
    src = tmp_path / "in.png"
    src.write_bytes(b"source-image")
    path = workflow_runner.run_face_detailer(str(src), "7")
    assert b"source-image" in comfy.uploads[0]
    assert comfy.queued[-1]["1"]["inputs"]["image"] == "uploaded_input.png"
    assert os.path.basename(path) == "row7_final_node123_00001_.png"


def test_rejected_workflow_error_names_the_node(comfy):
    comfy.mode = "reject"
    with pytest.raises(RuntimeError) as err:
        workflow_runner.run_txt2img("x", "y", "1")
    text = str(err.value)
    assert "rejected" in text
    assert "node 6" in text
    assert "Required input is missing" in text


def test_failed_job_raises(comfy):
    comfy.mode = "job_error"
    with pytest.raises(RuntimeError, match="job failed"):
        workflow_runner.run_txt2img("x", "y", "1")


def test_timeout_raises(comfy, monkeypatch):
    monkeypatch.setattr(comfyui_api, "GENERATION_TIMEOUT", 0)
    with pytest.raises(TimeoutError):
        comfyui_api.wait_for_completion("never")
