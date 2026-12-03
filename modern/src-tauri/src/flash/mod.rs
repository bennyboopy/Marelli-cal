//! Flash Manager backend.
//!
//! Step 4.5A provides the complete safety/preflight/session framework and a
//! deterministic simulator transport.  A real MPPS V18 USB transport is
//! intentionally NOT enabled until the exact interface protocol used by the
//! user's hardware has been captured and verified.

pub mod mm8gmc_checksum;
pub mod mpps_transport;

use base64::Engine;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::sync::Mutex;
use tauri::State;

use crate::detector::ecu::magneti::mm8gmc::{
    matches_supported_target, HARDWARE_ID, ROM_SIZE, SOFTWARE_ID, VARIANT_ID,
};

pub const MIN_WRITE_VOLTAGE: f32 = 12.2;

#[derive(Debug, Clone, Serialize)]
pub struct FlashCapabilityResponse {
    pub framework_version: String,
    pub simulation_transport: bool,
    pub real_mpps_v18_usb_transport: bool,
    pub supported_ecu: String,
    pub read_micro: bool,
    pub write_micro_simulated: bool,
    pub read_eeprom: bool,
    pub write_eeprom: bool,
    pub min_write_voltage: f32,
    pub note: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct FlashLogEntry {
    pub sequence: u64,
    pub level: String,
    pub message: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct FlashSessionStatus {
    pub connected: bool,
    pub transport: String,
    pub real_transport: bool,
    pub battery_voltage: f32,
    pub ecu_image_loaded: bool,
    pub backup_available: bool,
    pub ecu_sha256: Option<String>,
    pub hardware_id: Option<String>,
    pub software_id: Option<String>,
    pub variant_id: Option<String>,
    pub write_count: u32,
}

#[derive(Debug, Clone, Serialize)]
pub struct FlashReadResponse {
    pub image_base64: String,
    pub size: usize,
    pub sha256: String,
    pub checksum: mm8gmc_checksum::MM8GMCChecksumReport,
    pub backup_created: bool,
}

#[derive(Debug, Clone, Serialize)]
pub struct FlashPreflightCheck {
    pub id: String,
    pub label: String,
    pub passed: bool,
    pub blocking: bool,
    pub detail: String,
}

#[derive(Debug, Clone, Serialize)]
pub struct FlashPreflightReport {
    pub ready: bool,
    pub auto_checksum_correction_requested: bool,
    pub checksum_will_be_corrected: bool,
    pub prepared_sha256: Option<String>,
    pub checks: Vec<FlashPreflightCheck>,
    pub checksum: mm8gmc_checksum::MM8GMCChecksumReport,
}

#[derive(Debug, Clone, Serialize)]
pub struct FlashWriteResponse {
    pub success: bool,
    pub bytes_written: usize,
    pub write_count: u32,
    pub prepared_sha256: String,
    pub readback_sha256: String,
    pub readback_verified: bool,
    pub checksum_corrected: bool,
    pub checksum: mm8gmc_checksum::MM8GMCChecksumReport,
    pub phases: Vec<String>,
}

#[derive(Debug, Default)]
struct FlashSession {
    connected: bool,
    battery_voltage: f32,
    ecu_image: Option<Vec<u8>>,
    backup: Option<Vec<u8>>,
    logs: Vec<FlashLogEntry>,
    sequence: u64,
    write_count: u32,
}

#[derive(Debug, Default)]
pub struct FlashManagerState {
    inner: Mutex<FlashSession>,
}

fn sha256_hex(data: &[u8]) -> String {
    let digest = Sha256::digest(data);
    digest.iter().map(|b| format!("{b:02x}")).collect()
}

fn decode_base64(data: &str) -> Result<Vec<u8>, String> {
    base64::engine::general_purpose::STANDARD
        .decode(data)
        .map_err(|e| format!("invalid base64 image: {e}"))
}

fn push_log(session: &mut FlashSession, level: &str, message: impl Into<String>) {
    session.sequence += 1;
    session.logs.push(FlashLogEntry {
        sequence: session.sequence,
        level: level.to_string(),
        message: message.into(),
    });
    // Keep the in-memory session bounded. Export/capture can be added with the
    // real transport without allowing an indefinitely growing UI session.
    if session.logs.len() > 500 {
        let excess = session.logs.len() - 500;
        session.logs.drain(0..excess);
    }
}

fn status_from(session: &FlashSession) -> FlashSessionStatus {
    let sha = session.ecu_image.as_ref().map(|b| sha256_hex(b));
    FlashSessionStatus {
        connected: session.connected,
        transport: if session.connected {
            "MPPS V18 simulator".to_string()
        } else {
            "disconnected".to_string()
        },
        real_transport: false,
        battery_voltage: session.battery_voltage,
        ecu_image_loaded: session.ecu_image.is_some(),
        backup_available: session.backup.is_some(),
        ecu_sha256: sha,
        hardware_id: session.connected.then(|| HARDWARE_ID.to_string()),
        software_id: session.connected.then(|| SOFTWARE_ID.to_string()),
        variant_id: session.connected.then(|| VARIANT_ID.to_string()),
        write_count: session.write_count,
    }
}

fn check(id: &str, label: &str, passed: bool, blocking: bool, detail: impl Into<String>) -> FlashPreflightCheck {
    FlashPreflightCheck {
        id: id.to_string(),
        label: label.to_string(),
        passed,
        blocking,
        detail: detail.into(),
    }
}

fn build_preflight(
    session: &FlashSession,
    image: &[u8],
    auto_correct_checksum: bool,
) -> Result<(FlashPreflightReport, Vec<u8>), String> {
    let checksum_before = mm8gmc_checksum::analyze(image);
    let target_ok = matches_supported_target(image);
    let size_ok = image.len() == ROM_SIZE;
    let connected_ok = session.connected && session.ecu_image.is_some();
    let session_target_ok = session
        .ecu_image
        .as_deref()
        .map(matches_supported_target)
        .unwrap_or(false);
    let voltage_ok = session.battery_voltage >= MIN_WRITE_VOLTAGE;
    let backup_ok = session.backup.is_some();

    let mut prepared = image.to_vec();
    let mut checksum_corrected = false;
    let checksum_ok = if checksum_before.valid {
        true
    } else if auto_correct_checksum && target_ok {
        let (fixed, _) = mm8gmc_checksum::correct(image)?;
        prepared = fixed;
        checksum_corrected = true;
        true
    } else {
        false
    };

    let prepared_checksum = mm8gmc_checksum::analyze(&prepared);
    let prepared_sha = target_ok.then(|| sha256_hex(&prepared));

    let checks = vec![
        check(
            "transport",
            "Programming session established",
            connected_ok,
            true,
            if connected_ok { "simulator session connected" } else { "connect a Flash Manager session first" },
        ),
        check(
            "ecu_target",
            "Connected ECU target matches MM8GMC HW550 / 55236518",
            session_target_ok,
            true,
            if session_target_ok { "connected image passes strict HW/SW/boot signature" } else { "connected image is absent or not the supported target" },
        ),
        check(
            "image_size",
            "Write image is exactly 2 MiB",
            size_ok,
            true,
            format!("{} bytes", image.len()),
        ),
        check(
            "image_target",
            "Write image matches MM8GMC HW550 / 55236518",
            target_ok,
            true,
            if target_ok { "strict RCHW/header/HW/SW/variant signature passed" } else { "strict target signature rejected" },
        ),
        check(
            "voltage",
            "Battery/support voltage guard",
            voltage_ok,
            true,
            format!("{:.2} V; engineering guard minimum {:.2} V", session.battery_voltage, MIN_WRITE_VOLTAGE),
        ),
        check(
            "backup",
            "Original Micro backup captured in this session",
            backup_ok,
            true,
            if backup_ok { "backup exists from Read Micro" } else { "perform Read Micro before write" },
        ),
        check(
            "checksum",
            "MM8GMC flash checksum valid",
            checksum_ok && prepared_checksum.valid,
            true,
            if checksum_before.valid {
                format!("valid @ 0x{:X}", mm8gmc_checksum::CHECKSUM_OFFSET)
            } else if checksum_corrected {
                format!("invalid input; validated correction will be applied @ 0x{:X}", mm8gmc_checksum::CHECKSUM_OFFSET)
            } else {
                format!("invalid @ 0x{:X}; enable automatic validated checksum correction", mm8gmc_checksum::CHECKSUM_OFFSET)
            },
        ),
    ];

    let ready = checks.iter().all(|c| !c.blocking || c.passed);
    Ok((
        FlashPreflightReport {
            ready,
            auto_checksum_correction_requested: auto_correct_checksum,
            checksum_will_be_corrected: checksum_corrected,
            prepared_sha256: prepared_sha,
            checks,
            checksum: prepared_checksum,
        },
        prepared,
    ))
}

#[tauri::command]
pub fn flash_manager_capabilities() -> FlashCapabilityResponse {
    FlashCapabilityResponse {
        framework_version: "4.5A".to_string(),
        simulation_transport: true,
        real_mpps_v18_usb_transport: false,
        supported_ecu: format!("MM8GMC {} / {} / {}", HARDWARE_ID, SOFTWARE_ID, VARIANT_ID),
        read_micro: true,
        write_micro_simulated: true,
        read_eeprom: false,
        write_eeprom: false,
        min_write_voltage: MIN_WRITE_VOLTAGE,
        note: "Real MPPS V18 USB transport is intentionally disabled until the exact interface protocol is captured and verified. No physical ECU write can occur in Step 4.5A.".to_string(),
    }
}

#[tauri::command]
pub fn flash_simulator_connect(
    state: State<'_, FlashManagerState>,
    ecu_image_base64: String,
    battery_voltage: f32,
) -> Result<FlashSessionStatus, String> {
    let image = decode_base64(&ecu_image_base64)?;
    if !matches_supported_target(&image) {
        return Err("simulator target rejected: image is not verified MM8GMC HW550 / 55236518 / 8GMCC232".to_string());
    }
    let mut session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    *session = FlashSession::default();
    session.connected = true;
    session.battery_voltage = battery_voltage;
    session.ecu_image = Some(image);
    push_log(&mut session, "INFO", "Connected MPPS V18 simulator to verified MM8GMC target");
    push_log(&mut session, "INFO", format!("Support voltage {:.2} V", battery_voltage));
    Ok(status_from(&session))
}

#[tauri::command]
pub fn flash_disconnect(state: State<'_, FlashManagerState>) -> Result<FlashSessionStatus, String> {
    let mut session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    if session.connected {
        push_log(&mut session, "INFO", "Flash Manager session disconnected");
    }
    session.connected = false;
    Ok(status_from(&session))
}

#[tauri::command]
pub fn flash_set_voltage(
    state: State<'_, FlashManagerState>,
    battery_voltage: f32,
) -> Result<FlashSessionStatus, String> {
    if !(0.0..=20.0).contains(&battery_voltage) {
        return Err("support voltage must be between 0 and 20 V".to_string());
    }
    let mut session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    session.battery_voltage = battery_voltage;
    push_log(&mut session, "INFO", format!("Support voltage set to {:.2} V", battery_voltage));
    Ok(status_from(&session))
}

#[tauri::command]
pub fn flash_status(state: State<'_, FlashManagerState>) -> Result<FlashSessionStatus, String> {
    let session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    Ok(status_from(&session))
}

#[tauri::command]
pub fn flash_read_micro(state: State<'_, FlashManagerState>) -> Result<FlashReadResponse, String> {
    let mut session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    if !session.connected {
        return Err("no Flash Manager session connected".to_string());
    }
    let image = session.ecu_image.clone().ok_or_else(|| "connected session has no ECU image".to_string())?;
    if !matches_supported_target(&image) {
        return Err("connected ECU target no longer passes strict MM8GMC identification".to_string());
    }
    let backup_created = session.backup.is_none();
    if backup_created {
        session.backup = Some(image.clone());
    }
    let sha = sha256_hex(&image);
    push_log(&mut session, "INFO", format!("Read Micro complete: {} bytes, SHA256 {}", image.len(), sha));
    if backup_created {
        push_log(&mut session, "INFO", "Original session backup created from first Micro read");
    } else {
        push_log(&mut session, "INFO", "Micro read complete; original session backup preserved");
    }
    Ok(FlashReadResponse {
        image_base64: base64::engine::general_purpose::STANDARD.encode(&image),
        size: image.len(),
        sha256: sha,
        checksum: mm8gmc_checksum::analyze(&image),
        backup_created,
    })
}

#[tauri::command]
pub fn flash_get_original_backup(state: State<'_, FlashManagerState>) -> Result<FlashReadResponse, String> {
    let session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    let image = session.backup.as_ref().ok_or_else(|| "no original Micro backup exists in this session".to_string())?;
    Ok(FlashReadResponse {
        image_base64: base64::engine::general_purpose::STANDARD.encode(image),
        size: image.len(),
        sha256: sha256_hex(image),
        checksum: mm8gmc_checksum::analyze(image),
        backup_created: false,
    })
}

#[tauri::command]
pub fn flash_preflight_write(
    state: State<'_, FlashManagerState>,
    image_base64: String,
    auto_correct_checksum: bool,
) -> Result<FlashPreflightReport, String> {
    let image = decode_base64(&image_base64)?;
    let session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    let (report, _) = build_preflight(&session, &image, auto_correct_checksum)?;
    Ok(report)
}

#[tauri::command]
pub fn flash_simulate_write(
    state: State<'_, FlashManagerState>,
    image_base64: String,
    auto_correct_checksum: bool,
) -> Result<FlashWriteResponse, String> {
    let image = decode_base64(&image_base64)?;
    let mut session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    let (report, prepared) = build_preflight(&session, &image, auto_correct_checksum)?;
    if !report.ready {
        push_log(&mut session, "ERROR", "Simulated write blocked by preflight interlock");
        return Err("write blocked: Flash Manager preflight has one or more blocking failures".to_string());
    }

    let prepared_sha = sha256_hex(&prepared);
    let checksum_corrected = report.checksum_will_be_corrected;
    let phases = vec![
        "Preflight interlocks passed".to_string(),
        "Programming session entered (simulation)".to_string(),
        "Erase phase completed (simulation)".to_string(),
        format!("Programmed {} bytes (simulation)", prepared.len()),
        "Read-back complete (simulation)".to_string(),
        "Byte-for-byte read-back verification passed".to_string(),
    ];
    for phase in &phases {
        push_log(&mut session, "INFO", phase.clone());
    }

    session.ecu_image = Some(prepared.clone());
    session.write_count += 1;
    let readback = session.ecu_image.as_ref().expect("simulated ECU image just assigned");
    let readback_sha = sha256_hex(readback);
    let readback_verified = readback == &prepared;
    let checksum = mm8gmc_checksum::analyze(readback);

    if !readback_verified || !checksum.valid {
        push_log(&mut session, "ERROR", "Post-write verification failed");
        return Err("simulated write verification failed".to_string());
    }

    Ok(FlashWriteResponse {
        success: true,
        bytes_written: prepared.len(),
        write_count: session.write_count,
        prepared_sha256: prepared_sha,
        readback_sha256: readback_sha,
        readback_verified,
        checksum_corrected,
        checksum,
        phases,
    })
}

#[tauri::command]
pub fn flash_get_log(state: State<'_, FlashManagerState>) -> Result<Vec<FlashLogEntry>, String> {
    let session = state.inner.lock().map_err(|_| "flash session lock poisoned".to_string())?;
    Ok(session.logs.clone())
}

#[tauri::command]
pub fn flash_real_mpps_v18_connect() -> Result<(), String> {
    Err("Real MPPS V18 USB transport is not enabled in Step 4.5A. Capture and verify the exact V18 interface protocol before physical ECU operations are allowed.".to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn target_image() -> Vec<u8> {
        let mut data = vec![0xFF; ROM_SIZE];
        data[0x4000..0x4002].copy_from_slice(&[0x01, 0x5A]);
        data[0x4004..0x4008].copy_from_slice(&[0x00, 0x00, 0x07, 0x34]);
        data[0x1F0032..0x1F0036].copy_from_slice(&[0xAA, 0x55, 0xCC, 0x33]);
        data[0x1F0036..0x1F0036 + SOFTWARE_ID.len()].copy_from_slice(SOFTWARE_ID.as_bytes());
        data[0x1F004A..0x1F004A + HARDWARE_ID.len()].copy_from_slice(HARDWARE_ID.as_bytes());
        data[0x1F005A..0x1F005A + VARIANT_ID.len()].copy_from_slice(VARIANT_ID.as_bytes());
        mm8gmc_checksum::correct(&data).expect("checksum").0
    }

    #[test]
    fn target_checksum_round_trip() {
        let image = target_image();
        assert!(matches_supported_target(&image));
        assert!(mm8gmc_checksum::analyze(&image).valid);
    }

    #[test]
    fn preflight_requires_backup_and_voltage() {
        let image = target_image();
        let session = FlashSession {
            connected: true,
            battery_voltage: 11.9,
            ecu_image: Some(image.clone()),
            backup: None,
            ..Default::default()
        };
        let (report, _) = build_preflight(&session, &image, false).expect("preflight");
        assert!(!report.ready);
        assert!(report.checks.iter().any(|c| c.id == "voltage" && !c.passed));
        assert!(report.checks.iter().any(|c| c.id == "backup" && !c.passed));
    }

    #[test]
    fn preflight_accepts_verified_target_with_backup() {
        let image = target_image();
        let session = FlashSession {
            connected: true,
            battery_voltage: 13.5,
            ecu_image: Some(image.clone()),
            backup: Some(image.clone()),
            ..Default::default()
        };
        let (report, prepared) = build_preflight(&session, &image, false).expect("preflight");
        assert!(report.ready);
        assert_eq!(prepared, image);
    }
}
