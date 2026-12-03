export const MM8GMC_ECU_TYPE = "MM8GMC";

export const MM8GMC_FRONTEND_PROFILE = {
  ecuType: MM8GMC_ECU_TYPE,
  manufacturer: "Magneti Marelli",
  family: "8GM",
  processor: "MPC5565 / e200z6 VLE",
  hardware: "MM8GMCHW550",
  software: "55236518",
  variant: "8GMCC232",
  definitionRevision: "REV14",
  nativeMapCount: 46,
  byteOrder: "Big-endian",
  vehicleBrand: "Fiat",
  vehicleModel: "500",
  engine: "1.4 MultiAir",
  supportLabel: "Verified HW550 / 55236518 target",
} as const;

export function isMM8GMC(ecuType: string | null | undefined): boolean {
  const key = (ecuType || "").toUpperCase().replace(/[\s_-]/g, "");
  return key === "MM8GMC" || key === "8GMC" || key === "M8GMC";
}

export function isVerifiedMM8GMCTarget(args: {
  ecuType?: string | null;
  hardwareVersion?: string | null;
  softwareVersion?: string | null;
}): boolean {
  if (!isMM8GMC(args.ecuType)) return false;
  const hw = (args.hardwareVersion || "").trim().toUpperCase();
  const sw = (args.softwareVersion || "").trim().toUpperCase();
  return hw === MM8GMC_FRONTEND_PROFILE.hardware && sw === MM8GMC_FRONTEND_PROFILE.software;
}

export function mm8gmcProfileSummary(): string {
  const p = MM8GMC_FRONTEND_PROFILE;
  return `${p.definitionRevision} • ${p.nativeMapCount} built-in maps • ${p.byteOrder}`;
}


function asciiAt(data: ArrayLike<number>, offset: number, text: string): boolean {
  if (offset < 0 || offset + text.length > data.length) return false;
  for (let i = 0; i < text.length; i++) {
    if ((data[offset + i] & 0xff) !== text.charCodeAt(i)) return false;
  }
  return true;
}

/** Strict byte-level target guard used by export/DTC tools. */
export function isStrictMM8GMC55236518Image(data: ArrayLike<number>): boolean {
  if (data.length !== 0x200000) return false;
  if ((data[0x4000] & 0xff) !== 0x01 || (data[0x4001] & 0xff) !== 0x5a) return false;
  if ((data[0x4004] & 0xff) !== 0x00 || (data[0x4005] & 0xff) !== 0x00 ||
      (data[0x4006] & 0xff) !== 0x07 || (data[0x4007] & 0xff) !== 0x34) return false;
  if ((data[0x1f0032] & 0xff) !== 0xaa || (data[0x1f0033] & 0xff) !== 0x55 ||
      (data[0x1f0034] & 0xff) !== 0xcc || (data[0x1f0035] & 0xff) !== 0x33) return false;
  return asciiAt(data, 0x1f0036, "55236518") &&
    asciiAt(data, 0x1f004a, "MM8GMCHW550") &&
    asciiAt(data, 0x1f005a, "8GMCC232");
}
