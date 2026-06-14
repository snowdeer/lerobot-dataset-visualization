from pathlib import Path

import pyarrow.parquet as pq

from app.schemas.models import LocalDatasetInfo, SensorData, SeriesBatch


def _make_names(base: str, dim: int, given: list[str] | None) -> list[str]:
    if given and len(given) == dim:
        return given
    return [f"{base}_{i}" for i in range(dim)]


def read_sensor_data(parquet_path: Path, info: LocalDatasetInfo) -> SensorData | None:
    try:
        table = pq.read_table(
            parquet_path,
            columns=["timestamp", "action", "observation.state"],
        )

        timestamps: list[float] = [float(v) for v in table["timestamp"].to_pylist()]
        total_frames = len(timestamps)

        action_rows: list[list[float]] = table["action"].to_pylist()
        state_rows: list[list[float]] = table["observation.state"].to_pylist()

        action_dim = len(action_rows[0]) if action_rows else info.action_dim
        state_dim = len(state_rows[0]) if state_rows else info.state_dim

        action_cols = list(map(list, zip(*action_rows))) if action_rows else []
        state_cols = list(map(list, zip(*state_rows))) if state_rows else []

        return SensorData(
            fps=info.fps,
            total_frames=total_frames,
            timestamps=timestamps,
            action=SeriesBatch(
                names=_make_names("action", action_dim, info.action_names),
                data=action_cols,
            ),
            observation_state=SeriesBatch(
                names=_make_names("state", state_dim, info.state_names),
                data=state_cols,
            ),
        )
    except Exception:
        return None
