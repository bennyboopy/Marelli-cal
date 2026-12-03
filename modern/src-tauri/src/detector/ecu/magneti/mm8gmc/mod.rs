//! Magneti Marelli MM8GMC detector for the verified Fiat HW550 / 55236518 target.
//!
//! Step 2 intentionally supports ONE exact software target.  This is not a
//! generic 8GMC morphology scanner: the binary must pass the fixed hardware,
//! software and boot-header signatures below before any calibration addresses
//! are emitted.  The 46 REV14 calibration objects are compiled into the Rust
//! binary from the checked-in XDF so users do not need to import an XDF.

use crate::models::{DataType, DetectedMap, MapDimensions};
use crate::xdf_import::parse_xdf;

pub const ROM_SIZE: usize = 2_097_152;
pub const SOFTWARE_ID: &str = "55236518";
pub const HARDWARE_ID: &str = "MM8GMCHW550";
pub const VARIANT_ID: &str = "8GMCC232";
pub const REV14_MAP_COUNT: usize = 46;

const RCHW_OFFSET: usize = 0x0000_4000;
const RESET_VECTOR_OFFSET: usize = 0x0000_4004;
const HEADER_MAGIC_OFFSET: usize = 0x001F_0032;
const SOFTWARE_ID_OFFSET: usize = 0x001F_0036;
const HARDWARE_ID_OFFSET: usize = 0x001F_004A;
const VARIANT_ID_OFFSET: usize = 0x001F_005A;

const REV14_XDF: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../definitions/marellical8gm/MM8GMC_55236518_68083996AK_REV14_20260922.xdf"
));

/// Exact target guard shared by ECU identification and map detection.
///
/// Deliberately requires several independent signatures.  File size by itself
/// is never enough to call a 2 MiB image MM8GMC.
pub fn matches_supported_target(data: &[u8]) -> bool {
    if data.len() != ROM_SIZE {
        return false;
    }

    // MPC5565 boot header used by the verified image: RCHW 0x015A and reset
    // vector 0x00000734.
    if data.get(RCHW_OFFSET..RCHW_OFFSET + 2) != Some(&[0x01, 0x5A][..]) {
        return false;
    }
    if data.get(RESET_VECTOR_OFFSET..RESET_VECTOR_OFFSET + 4)
        != Some(&[0x00, 0x00, 0x07, 0x34][..])
    {
        return false;
    }

    if data.get(HEADER_MAGIC_OFFSET..HEADER_MAGIC_OFFSET + 4)
        != Some(&[0xAA, 0x55, 0xCC, 0x33][..])
    {
        return false;
    }
    if data.get(SOFTWARE_ID_OFFSET..SOFTWARE_ID_OFFSET + SOFTWARE_ID.len())
        != Some(SOFTWARE_ID.as_bytes())
    {
        return false;
    }
    if data.get(HARDWARE_ID_OFFSET..HARDWARE_ID_OFFSET + HARDWARE_ID.len())
        != Some(HARDWARE_ID.as_bytes())
    {
        return false;
    }
    if data.get(VARIANT_ID_OFFSET..VARIANT_ID_OFFSET + VARIANT_ID.len())
        != Some(VARIANT_ID.as_bytes())
    {
        return false;
    }

    true
}

#[derive(Debug, Default, Clone, Copy)]
pub struct MM8GMCDetector;

impl MM8GMCDetector {
    pub fn new() -> Self {
        Self
    }

    /// Emit the REV14 fixed-address calibration set for the verified target.
    /// An unsupported or near-match image returns no maps rather than guessing.
    pub fn detect(&self, data: &[u8]) -> Vec<DetectedMap> {
        if !matches_supported_target(data) {
            log::warn!(
                "MM8GMC detector rejected image: target signatures do not match HW550 / {}",
                SOFTWARE_ID
            );
            return Vec::new();
        }

        let mut maps = parse_xdf(REV14_XDF, data.len() as u32);

        // REV14 table 0x5025 is encoded as a one-cell XDFTABLE whose data
        // lives on its X axis rather than a Z axis.  ZedSuite's generic XDF
        // importer intentionally skips that unusual shape, so the native
        // detector adds the verified scalar explicitly instead of changing
        // generic XDF semantics for every ECU family.
        maps.insert(33, stoichiometric_afr_constant());

        for map in &mut maps {
            // These definitions are now emitted by the built-in detector, not
            // a user-imported XDF mappack.
            map.external_source = None;
            // Location/geometry confidence is high because support is locked
            // to one exact software target.  Semantic uncertainty remains in
            // the REV14 titles/descriptions (e.g. SEMANTIC PARTIAL).
            map.confidence = 0.98;
            if let Some(desc) = map.description.take() {
                map.description = Some(format!("MM8GMC REV14 built-in | {desc}"));
            }
        }

        if maps.len() != REV14_MAP_COUNT {
            log::error!(
                "MM8GMC REV14 definition count mismatch: expected {}, got {}",
                REV14_MAP_COUNT,
                maps.len()
            );
        }

        maps
    }
}


fn stoichiometric_afr_constant() -> DetectedMap {
    let mut map = DetectedMap::new(
        0x001C_A3B6,
        2,
        MapDimensions::TwoDimensional { rows: 1, cols: 1 },
        DataType::UInt16,
    );
    map.name = Some("Stoichiometric Air/Fuel Ratio Constant [EXEC-BOUND]".to_string());
    map.unit = Some("AFR".to_string());
    map.description = Some(
        "ROM scalar 0x1CA3B6. Executable closure proves final lambda (Q10, raw/1024) is multiplied by this constant and shifted by 6, yielding AFR*16000. Engineering scale X/1000; stock 14.950 AFR. VERY HIGH confidence; exact Marelli symbol unresolved."
            .to_string(),
    );
    map.confidence = 0.98;
    map.correction_factor = Some(0.001);
    map.offset = Some(0.0);
    map.category = Some("Fuel / Lambda".to_string());
    map.subcategory = Some("Fuel / Lambda".to_string());
    map
}

#[cfg(test)]
mod tests {
    use super::*;

    fn synthetic_target() -> Vec<u8> {
        let mut data = vec![0xFFu8; ROM_SIZE];
        data[RCHW_OFFSET..RCHW_OFFSET + 2].copy_from_slice(&[0x01, 0x5A]);
        data[RESET_VECTOR_OFFSET..RESET_VECTOR_OFFSET + 4]
            .copy_from_slice(&[0x00, 0x00, 0x07, 0x34]);
        data[HEADER_MAGIC_OFFSET..HEADER_MAGIC_OFFSET + 4]
            .copy_from_slice(&[0xAA, 0x55, 0xCC, 0x33]);
        data[SOFTWARE_ID_OFFSET..SOFTWARE_ID_OFFSET + SOFTWARE_ID.len()]
            .copy_from_slice(SOFTWARE_ID.as_bytes());
        data[HARDWARE_ID_OFFSET..HARDWARE_ID_OFFSET + HARDWARE_ID.len()]
            .copy_from_slice(HARDWARE_ID.as_bytes());
        data[VARIANT_ID_OFFSET..VARIANT_ID_OFFSET + VARIANT_ID.len()]
            .copy_from_slice(VARIANT_ID.as_bytes());
        data
    }

    #[test]
    fn exact_target_signature_matches() {
        assert!(matches_supported_target(&synthetic_target()));
    }

    #[test]
    fn wrong_software_is_rejected() {
        let mut data = synthetic_target();
        data[SOFTWARE_ID_OFFSET] = b'0';
        assert!(!matches_supported_target(&data));
    }

    #[test]
    fn rev14_emits_46_native_maps() {
        let data = synthetic_target();
        let maps = MM8GMCDetector::new().detect(&data);
        assert_eq!(maps.len(), REV14_MAP_COUNT);
        assert!(maps.iter().all(|m| m.external_source.is_none()));

        let lambda = maps
            .iter()
            .find(|m| m.name.as_deref() == Some("Base Hot Lambda"))
            .expect("Base Hot Lambda must exist");
        assert_eq!(lambda.address, 0x001E_11B6);
        assert_eq!(lambda.x_axis_address, Some(0x001C_A710));

        let air_model = maps
            .iter()
            .find(|m| {
                m.name.as_deref()
                    == Some("Cylinder Filling / VE Correction vs Pressure and RPM [EXEC-BOUND]")
            })
            .expect("REV14 air-model surface must exist");
        assert_eq!(air_model.address, 0x001C_A812);
        assert_eq!(air_model.x_axis_address, Some(0x001C_A324));
        assert_eq!(air_model.y_axis_address, Some(0x001C_A72C));
    }
}
