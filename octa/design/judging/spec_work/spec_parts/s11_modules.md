| Module | Holds |
|---|---|
| `tissue.py` | randomness fixed in the tissue (6.1) |
| `layers.py` | the layer model (section 2) |
| `hemo.py` | blood (5.4) |
| `beds.py` | the two generators, which know nothing of the retina (3.1, 3.6) |
| `wiring.py` | what is decided once per eye (sections 4 and 5) |
| `capillaries.py` | one field: beds, ties, depth, lumens, flow, tables |
| `interchange.py` | files of format version 1 (1.3) |

Public names; everything else is private to its module:

```
# tissue.py
Box = tuple[float, float, float, float]      # x0, x1, y0, y1
STREAMS: dict[str, int]
def seed_key(seed: int) -> np.uint64
def hash_u64(key: np.uint64, stream: int, *keys: np.ndarray) -> np.ndarray
def hash01(key: np.uint64, stream: int, *keys: np.ndarray) -> np.ndarray
def hash_normal(key: np.uint64, stream: int, *keys: np.ndarray) -> np.ndarray
def trait(key: np.uint64, index: int) -> float
def lattice(key: np.uint64, stream: int, spacing: float, box: Box, jitter: float
            ) -> tuple[np.ndarray, np.ndarray, np.ndarray]          # points, cell index i, j
def square_lattice(key: np.uint64, stream: int, pitch: float, angle: float, box: Box, jitter: float
                   ) -> tuple[np.ndarray, np.ndarray, np.ndarray]   # points, cell index i, j
def waves(key: np.uint64, stream: int, lengths: tuple[float, float], count: int = 24
          ) -> tuple[np.ndarray, np.ndarray]                        # wave vectors, phases
def noise(xy: np.ndarray, field: tuple[np.ndarray, np.ndarray]) -> np.ndarray

# hemo.py
def relative_viscosity(diameter_um: np.ndarray, haematocrit: float) -> np.ndarray
def conductance(radius: np.ndarray, length: np.ndarray, haematocrit: float) -> np.ndarray
def path_sum(parent: np.ndarray, cost: np.ndarray) -> np.ndarray
def solve(n_nodes: int, a: np.ndarray, b: np.ndarray, g: np.ndarray, source: np.ndarray,
          fixed: np.ndarray, fixed_value: np.ndarray) -> tuple[np.ndarray, np.ndarray]  # pressure, solved

# beds.py
Field = Callable[[np.ndarray], np.ndarray]   # points (n, 2) in, one value each out
def plexus_mesh(key: np.uint64, stream: int, box: Box, cells_per_area: Field, axis: Field,
                stretch: Field, kind_of_place: Field, always: PointSet | None = None,
                params: dict[str, Any] | None = None) -> BedMesh
def radial_bed(key: np.uint64, stream: int, box: Box, length_per_area: Field, axis: Field,
               present: Field, params: dict[str, Any] | None = None) -> Polylines

# wiring.py
def eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any] | None = None,
             layer_params: dict[str, Any] | None = None) -> EyePlan

# capillaries.py
PARAMS: dict[str, Any]
def parameters(params: dict[str, Any] | None) -> dict[str, Any]
def check_field(state: dict[str, Any], centre: tuple[float, float], side: float,
                params: dict[str, Any]) -> None
def network(state: dict[str, Any], nodes: pd.DataFrame, centre: tuple[float, float], side: float,
            params: dict[str, Any] | None = None, layer_params: dict[str, Any] | None = None,
            plan: EyePlan | None = None, flow: bool = True
            ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]  # nodes, segments, meta

# interchange.py
def save(prefix: str | Path, nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any],
         layer_grid: dict[str, np.ndarray]) -> None
def load(prefix: str | Path
         ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]
def validate(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None
def layer_grid(layers: Layers, centre: tuple[float, float], side: float, margin: float,
               step: float = 0.02) -> dict[str, np.ndarray]

# layers.py
LAYER_PARAMS: dict[str, Any]
def parameters(params: dict[str, Any] | None) -> dict[str, Any]
