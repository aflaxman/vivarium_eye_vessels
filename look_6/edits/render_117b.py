E = [
('''    from vivarium_eye_vessels.octa import compose
    FEET = compose.grey_at_feet
''', ''),
('''AS_IT_WAS = acquire._series_of_cell
''', '''AS_IT_WAS = acquire._series_of_cell
from vivarium_eye_vessels.octa import compose
FEET = compose.grey_at_feet  # here and not in one(): a process draws several eyes, and what the last version has set must not be taken for the rule of the preset
'''),
]
