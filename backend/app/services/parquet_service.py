from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq

from app.schemas.models import LocalDatasetInfo, SensorData, SeriesBatch


def _make_names(base: str, dim: int, given: list[str] | None) -> list[str]:
    if given and len(given) == dim:
        return given
    return [f"{base}_{i}" for i in range(dim)]


_ACTION_COLS = ["action", "base_actions", "residual_actions"]
_STATE_COLS = ["observation.state", "state"]


def _find_col(available: set[str], candidates: list[str]) -> str | None:
    for c in candidates:
        if c in available:
            return c
    return None


def read_sensor_data(
    parquet_path: Path,
    info: LocalDatasetInfo,
    episode_index: int | None = None,
) -> SensorData | None:
    try:
        schema_cols = set(pq.read_schema(parquet_path).names)

        action_col = _find_col(schema_cols, _ACTION_COLS)
        state_col = _find_col(schema_cols, _STATE_COLS)

        cols_to_read = ["timestamp"]
        if action_col:
            cols_to_read.append(action_col)
        if state_col:
            cols_to_read.append(state_col)
        # 청크 파일인 경우 episode_index 컬럼도 읽어서 필터링
        if episode_index is not None and "episode_index" in schema_cols:
            cols_to_read.append("episode_index")

        table = pq.read_table(parquet_path, columns=cols_to_read)

        # 청크 파일: episode_index 로 필터링
        if episode_index is not None and "episode_index" in table.column_names:
            table = table.filter(pc.equal(table.column("episode_index"), episode_index))

        timestamps: list[float] = [float(v) for v in table["timestamp"].to_pylist()]
        total_frames = len(timestamps)

        action_rows: list[list[float]] = table[action_col].to_pylist() if action_col else []
        state_rows: list[list[float]] = table[state_col].to_pylist() if state_col else []

        # 각 행이 스칼라인 경우 리스트로 래핑, 2D인 경우 첫 번째 스텝만 사용
        if action_rows:
            first = action_rows[0]
            if not isinstance(first, (list, tuple)):
                action_rows = [[v] for v in action_rows]
            elif first and isinstance(first[0], (list, tuple)):
                # shape [T, D] → 현재 프레임 예측값만 사용
                action_rows = [row[0] for row in action_rows]
        if state_rows:
            first = state_rows[0]
            if not isinstance(first, (list, tuple)):
                state_rows = [[v] for v in state_rows]
            elif first and isinstance(first[0], (list, tuple)):
                state_rows = [row[0] for row in state_rows]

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
