"""Export the fitted XGBoost model to ONNX.

AutoXGBoost's preprocessing (imputation, encoding, scaling) runs in pandas, so
the ONNX graph covers the **booster only**. At inference time, run
``trainer.preprocessor.transform(X)`` first and feed the result as float32::

    from autoxgb.integrations.onnx import export_onnx, onnx_input
    path = export_onnx(trainer, "model.onnx")

    import onnxruntime as ort
    sess = ort.InferenceSession(str(path))
    outputs = sess.run(None, {"input": onnx_input(trainer, X_new)})

For classifiers ``outputs`` is ``[labels, probabilities]`` where labels are the
encoded class indices; map them back with ``trainer.classes_``.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from autoxgb.training.trainer import AutoXGBTrainer


def onnx_input(trainer: AutoXGBTrainer, X: pd.DataFrame) -> np.ndarray:
    """Preprocess raw features into the float32 matrix the ONNX graph expects."""
    return trainer._encode(X).to_numpy(dtype=np.float32)


def export_onnx(trainer: AutoXGBTrainer, path: str | Path, target_opset: int = 15) -> Path:
    """Export the booster to ONNX. Fitted calibration mappings are unsupported."""
    if trainer.calibrator_ is not None:
        raise ValueError("ONNX export cannot preserve probability calibration. Use trainer.save().")

    from onnxmltools.convert import convert_xgboost
    from onnxmltools.convert.common.data_types import FloatTensorType

    if trainer.model is None:
        raise ValueError("Trainer is not fitted")
    n_features = len(trainer.feature_names or [])

    # onnxmltools expects feature names of the form f0, f1, ... on the booster.
    booster = trainer.model.get_booster()
    original = booster.feature_names
    booster.feature_names = [f"f{i}" for i in range(n_features)]
    try:
        onx = convert_xgboost(
            trainer.model,
            initial_types=[("input", FloatTensorType([None, n_features]))],
            target_opset=target_opset,
        )
    finally:
        booster.feature_names = original

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(onx.SerializeToString())
    return path
