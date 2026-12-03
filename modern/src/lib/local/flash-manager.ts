import { invoke } from '@tauri-apps/api/core';
import { bytesToBase64 } from '@/lib/local/detector';

export interface FlashCapabilities {
  framework_version: string;
  simulation_transport: boolean;
  real_mpps_v18_usb_transport: boolean;
  supported_ecu: string;
  read_micro: boolean;
  write_micro_simulated: boolean;
  read_eeprom: boolean;
  write_eeprom: boolean;
  min_write_voltage: number;
  note: string;
}

export interface FlashSessionStatus {
  connected: boolean;
  transport: string;
  real_transport: boolean;
  battery_voltage: number;
  ecu_image_loaded: boolean;
  backup_available: boolean;
  ecu_sha256?: string | null;
  hardware_id?: string | null;
  software_id?: string | null;
  variant_id?: string | null;
  write_count: number;
}

export interface MM8GMCChecksumReport {
  supported: boolean;
  valid: boolean;
  stored_word: number;
  stored_complement: number;
  expected_word: number;
  expected_complement: number;
  checksum_offset: number;
  full_image_sum_mod_65536: number;
}

export interface FlashReadResponse {
  image_base64: string;
  size: number;
  sha256: string;
  checksum: MM8GMCChecksumReport;
  backup_created: boolean;
}

export interface FlashPreflightCheck {
  id: string;
  label: string;
  passed: boolean;
  blocking: boolean;
  detail: string;
}

export interface FlashPreflightReport {
  ready: boolean;
  auto_checksum_correction_requested: boolean;
  checksum_will_be_corrected: boolean;
  prepared_sha256?: string | null;
  checks: FlashPreflightCheck[];
  checksum: MM8GMCChecksumReport;
}

export interface FlashWriteResponse {
  success: boolean;
  bytes_written: number;
  write_count: number;
  prepared_sha256: string;
  readback_sha256: string;
  readback_verified: boolean;
  checksum_corrected: boolean;
  checksum: MM8GMCChecksumReport;
  phases: string[];
}

export interface FlashLogEntry {
  sequence: number;
  level: string;
  message: string;
}

export function getFlashCapabilities(): Promise<FlashCapabilities> {
  return invoke<FlashCapabilities>('flash_manager_capabilities');
}

export function connectFlashSimulator(ecuImage: Uint8Array, batteryVoltage: number): Promise<FlashSessionStatus> {
  return invoke<FlashSessionStatus>('flash_simulator_connect', {
    ecuImageBase64: bytesToBase64(ecuImage),
    batteryVoltage,
  });
}

export function disconnectFlashManager(): Promise<FlashSessionStatus> {
  return invoke<FlashSessionStatus>('flash_disconnect');
}

export function setFlashVoltage(batteryVoltage: number): Promise<FlashSessionStatus> {
  return invoke<FlashSessionStatus>('flash_set_voltage', { batteryVoltage });
}

export function getFlashStatus(): Promise<FlashSessionStatus> {
  return invoke<FlashSessionStatus>('flash_status');
}

export function readFlashMicro(): Promise<FlashReadResponse> {
  return invoke<FlashReadResponse>('flash_read_micro');
}

export function getOriginalFlashBackup(): Promise<FlashReadResponse> {
  return invoke<FlashReadResponse>('flash_get_original_backup');
}

export function preflightFlashWrite(image: Uint8Array, autoCorrectChecksum: boolean): Promise<FlashPreflightReport> {
  return invoke<FlashPreflightReport>('flash_preflight_write', {
    imageBase64: bytesToBase64(image),
    autoCorrectChecksum,
  });
}

export function simulateFlashWrite(image: Uint8Array, autoCorrectChecksum: boolean): Promise<FlashWriteResponse> {
  return invoke<FlashWriteResponse>('flash_simulate_write', {
    imageBase64: bytesToBase64(image),
    autoCorrectChecksum,
  });
}

export function getFlashLog(): Promise<FlashLogEntry[]> {
  return invoke<FlashLogEntry[]>('flash_get_log');
}

export function connectRealMppsV18(): Promise<void> {
  return invoke<void>('flash_real_mpps_v18_connect');
}
