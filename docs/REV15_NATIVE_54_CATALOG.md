# REV15 Native 54-Map Catalog

Generated from the project REV15 XDF and normalized into the shared core.

| ID | Category | Address | Geometry | Type | Units | Modern write policy | Confidence |
|---|---|---:|---:|---|---|---|---|
| 0x5000 | Fuel / Lambda | `0x1E11B6` | 20×14 | U16 BE | lambda | effect_tuner_lambda | HIGH |
| 0x5001 | Fuel / Lambda | `0x1E13E6` | 20×14 | U16 BE | lambda | expert_only | HIGH |
| 0x5002 | Fuel / Lambda | `0x1E1A38` | 20×14 | U16 BE | lambda | effect_tuner_lambda | HIGH |
| 0x5003 | MultiAir / VVA | `0x1CD986` | 24×24 | U16 BE | deg | effect_tuner_vva | VERY_HIGH |
| 0x5004 | Driver Request | `0x1D547A` | 16×16 | S16 BE | request | expert_only | HIGH_STRUCTURE |
| 0x5005 | Driver Request | `0x1D567A` | 16×16 | S16 BE | request | expert_only | HIGH_STRUCTURE |
| 0x5006 | Driver Request | `0x1D587A` | 16×16 | S16 BE | request | expert_only | HIGH_STRUCTURE |
| 0x5007 | Driver Request | `0x1D5A7A` | 16×16 | S16 BE | request | expert_only | HIGH_STRUCTURE |
| 0x5008 | Driver Request | `0x1D5E3A` | 16×16 | S16 BE | request | expert_only | HIGH_STRUCTURE |
| 0x5009 | Driver Request | `0x1D603A` | 16×16 | S16 BE | request | expert_only | HIGH_STRUCTURE |
| 0x500A | Research / Partial | `0x1D5C7A` | 7×16 | S16 BE | request | read_only | EXEC_BOUND_RESEARCH |
| 0x500B | Research / Partial | `0x1D5D5A` | 7×16 | S16 BE | request | read_only | EXEC_BOUND_RESEARCH |
| 0x5010 | Ignition | `0x1DE13A` | 20×14 | S16 BE | deg | read_only | HIGH |
| 0x5011 | Ignition | `0x1DD67A` | 20×14 | S16 BE | deg | read_only | HIGH |
| 0x5012 | Ignition | `0x1DD21A` | 20×14 | S16 BE | deg | read_only | HIGH |
| 0x5013 | Protection / Limits | `0x1E1F1A` | 1×16 | U16 BE | lambda | read_only | HIGH |
| 0x5014 | Protection / Limits | `0x1E171A` | 1×16 | U16 BE | lambda | read_only | HIGH |
| 0x5015 | Protection / Limits | `0x1CA7AC` | 1×1 | U16 BE | lambda | read_only | MEDIUM_HIGH |
| 0x5016 | Research / Partial | `0x1E1EF2` | 1×16 | U16 BE | lambda-like | read_only | EXEC_BOUND_RESEARCH |
| 0x5017 | Research / Partial | `0x1DF48C` | 1×20 | S16 BE | deg | read_only | RESEARCH_PARTIAL |
| 0x5018 | Research / Partial | `0x1CF62C` | 20×24 | U16 BE | raw | read_only | RESEARCH_PARTIAL |
| 0x5019 | Research / Partial | `0x1DFC00` | 1×12 | U16 BE | raw counts | read_only | RESEARCH_PARTIAL |
| 0x501A | Research / Partial | `0x1DFC30` | 1×12 | U16 BE | raw counts | read_only | RESEARCH_PARTIAL |
| 0x501B | Research / Partial | `0x1E1CC2` | 20×14 | U16 BE | lambda-like | read_only | EXEC_BOUND_RESEARCH |
| 0x501C | Ignition | `0x1CAAF8` | 20×14 | U16 BE | deg | read_only | EXEC_BOUND_RESEARCH |
| 0x501D | Ignition | `0x1CAAD8` | 1×16 | U16 BE | % torque loss | read_only | EXEC_BOUND_RESEARCH |
| 0x501E | Ignition | `0x1CA5AA` | 1×16 | U16 BE | % torque loss | read_only | EXEC_BOUND_RESEARCH |
| 0x501F | Diagnostic / Monitors | `0x1C139A` | 1×1 | U16 BE | RPM | read_only | EXEC_BOUND_RESEARCH |
| 0x5020 | Diagnostic / Monitors | `0x1C1394` | 1×1 | U8 BE | raw speed counts | read_only | EXEC_BOUND_RESEARCH |
| 0x5021 | Research / Partial | `0x1DF4B4` | 20×9 | U16 BE | raw counts | read_only | EXEC_BOUND_RESEARCH |
| 0x5022 | Research / Partial | `0x1DF9C0` | 20×9 | U16 BE | raw counts | read_only | RESEARCH_PARTIAL |
| 0x5023 | Research / Partial | `0x1DF740` | 20×8 | U16 BE | raw counts | read_only | EXEC_BOUND_RESEARCH |
| 0x5024 | Research / Partial | `0x1DF880` | 20×8 | U16 BE | raw counts | read_only | RESEARCH_PARTIAL |
| 0x5025 | Fuel / Lambda | `0x1CA3B6` | 1×1 | U16 BE | AFR | injector_studio_fuel | HIGH |
| 0x5026 | Ignition | `0x1CAACC` | 1×6 | S16 BE | deg | read_only | EXEC_BOUND_RESEARCH |
| 0x5027 | Air / Pressure Model | `0x1CA21A` | 1×1 | U8 BE | mode | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x5028 | Air / Pressure Model | `0x1CA812` | 24×12 | U16 BE | raw filling correction | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x5029 | Air / Pressure Model | `0x1CA6B4` | 1×1 | U16 BE | kPa abs | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x502A | Air / Pressure Model | `0x1E05B8` | 1×1 | U16 BE | kPa abs | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x502B | Air / Pressure Model | `0x1E05BA` | 1×1 | U16 BE | kPa abs | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x502C | Air / Pressure Model | `0x1E05BE` | 1×1 | U16 BE | raw coefficient | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x502D | Air / Pressure Model | `0x1E05C0` | 1×1 | S16 BE | raw ADC offset | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x502E | Air / Pressure Model | `0x1D11B4` | 1×20 | U16 BE | kPa abs | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x502F | Air / Pressure Model | `0x1D11DC` | 1×20 | U16 BE | kPa abs | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x5030 | Air / Pressure Model | `0x1D1254` | 1×20 | U16 BE | kPa abs | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x5031 | Air / Pressure Model | `0x1D1394` | 1×20 | U16 BE | kPa abs | read_only | HIGH_STRUCTURE_SEMANTIC_CAUTION |
| 0x5032 | Fuel / Lambda | `0x1DFD88` | 1×1 | U16 BE | raw inverse-flow coefficient | injector_studio_only | REV15_RESEARCH |
| 0x5033 | Fuel / Lambda | `0x1DFBD0` | 1×12 | U16 BE | raw (us-like addend) | injector_studio_paired_delta_only | REV15_RESEARCH |
| 0x5034 | Fuel / Lambda | `0x1DFC68` | 1×16 | U16 BE | raw correction | read_only | REV15_RESEARCH |
| 0x5035 | Fuel / Lambda | `0x1DFCA8` | 1×16 | U16 BE | raw correction | read_only | REV15_RESEARCH |
| 0x5036 | Fuel / Lambda | `0x1DFD28` | 1×16 | S16 BE | signed raw (us-like correction) | injector_studio_paired_delta_only | REV15_RESEARCH |
| 0x5037 | Fuel / Lambda | `0x1DFD8A` | 1×5 | U16 BE | raw (us-like floor) | injector_studio_manual_only | REV15_RESEARCH |
| 0x5038 | MultiAir / VVA | `0x1CA21E` | 1×1 | U16 BE | deg C (provisional) | read_only | REV15_RESEARCH |
| 0x5039 | Protection / Limits | `0x1CAABE` | 1×1 | U16 BE | RPM (empirical) | read_only | REV15_RESEARCH |

## Native normalization corrections

- `0x5025` Stoichiometric AFR is represented natively at `0x1CA3B6` even though its XDF encodes the scalar on the X axis only.
- `0x5026` Ignition reference state offsets are S16 BE.
- `0x502D` MAP instance-3 input offset is S16 BE.
- `0x5036` Injector signed voltage opening correction is S16 BE; verified tail is `-25, -50`.
- `0x5020` and `0x5027` are 8-bit objects.

The Modern detector must expose exactly 54 native maps; the Classic catalog uses the same descriptors by default.
