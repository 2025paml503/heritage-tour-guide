import torch
if not hasattr(torch.jit, "script"): torch.jit.script = lambda obj=None, *a, **k: obj if obj is not None else (lambda f: f)
if not hasattr(torch.jit, "trace"): torch.jit.trace = lambda obj=None, *a, **k: obj if obj is not None else (lambda f: f)
from transformers import VitsModel, AutoTokenizer
print("OK: imported", VitsModel.__name__, "and", AutoTokenizer.__name__, "with torch", torch.__version__)
