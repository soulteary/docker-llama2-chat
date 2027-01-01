from pathlib import Path
import runpy
import sys
from unittest.mock import patch


for directory in sorted(Path(".").glob("llama2-*")):
    sys.path.insert(0, str(directory.resolve()))
    try:
        import model

        prompt = model.get_prompt("next", [("first", "one")], "system")
        assert "first" in prompt and "one" in prompt and "next" in prompt
        with patch.object(model, "run", return_value=iter(["one", "two"])):
            app = runpy.run_path(str(directory / "app.py"))
            history = app["display_input"]("first", [])
            answer = list(app["generate"]("first", history, "system", 8, 0.8, 0.9, 4))[-1]
            assert answer[-1]["content"] == "two"
            assert app["chatbot"].postprocess(answer)
            assert app["delete_prev_fn"](answer) == ([], "first")
    finally:
        sys.modules.pop("model", None)
        sys.path.pop(0)
