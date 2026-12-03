export type MM8GMCDTCConfidence = "VERY HIGH" | "HIGH";

export interface MM8GMCDTCRule {
  code: string;
  address: number;
  expectedHex: string;
  maskedHex: string;
  description: string;
  confidence: MM8GMCDTCConfidence;
  evidence: string;
}

export type MM8GMCDTCState = "active" | "masked" | "mismatch" | "out_of_range";

export const MM8GMC_DTC_RULES: readonly MM8GMCDTCRule[] = [
  {
    code: "P0420",
    address: 0x1c232c,
    expectedHex: "001804207B97FFFF00CA0000",
    maskedHex: "000000007B97FFFF00CA0000",
    description: "Catalyst system efficiency below threshold",
    confidence: "VERY HIGH",
    evidence: "Directly validated by the supplied Eurodrive Stage 2 image.",
  },
  {
    code: "P0137",
    address: 0x1c2398,
    expectedHex: "002101377B97FFFF00B90000",
    maskedHex: "000000007B97FFFF00B90000",
    description: "Rear/downstream O2 sensor circuit low voltage",
    confidence: "HIGH",
    evidence: "Resolved downstream-O2 metadata registration record.",
  },
  {
    code: "P0138",
    address: 0x1c2248,
    expectedHex: "000501386B93FFFF00050000",
    maskedHex: "000000006B93FFFF00050000",
    description: "Rear/downstream O2 sensor circuit high voltage",
    confidence: "HIGH",
    evidence: "Resolved downstream-O2 metadata registration record.",
  },
  {
    code: "P0139",
    address: 0x1c23a4,
    expectedHex: "002201397B97FFFF00BA0000",
    maskedHex: "000000007B97FFFF00BA0000",
    description: "Rear/downstream O2 sensor slow response",
    confidence: "HIGH",
    evidence: "Resolved downstream-O2 metadata registration record.",
  },
  {
    code: "P0140",
    address: 0x1c23b0,
    expectedHex: "002301407B97FFFF00BB0000",
    maskedHex: "000000007B97FFFF00BB0000",
    description: "Rear/downstream O2 sensor no activity detected",
    confidence: "HIGH",
    evidence: "Resolved downstream-O2 metadata registration record.",
  },
  {
    code: "P0141",
    address: 0x1c23c8,
    expectedHex: "002501417B97FFFF00BD0000",
    maskedHex: "000000007B97FFFF00BD0000",
    description: "Rear/downstream O2 sensor heater circuit",
    confidence: "HIGH",
    evidence: "Resolved downstream-O2 heater metadata registration record.",
  },
] as const;

export const MM8GMC_DTC_PRESETS = {
  catalystOnly: ["P0420"],
  rearO2AndCatalyst: ["P0420", "P0137", "P0138", "P0139", "P0140", "P0141"],
} as const;

export const MM8GMC_PRESERVED_UPSTREAM_DTC_CODES = ["P0131", "P0132", "P0133", "P0135"] as const;

function hexToBytes(hex: string): Uint8Array {
  const clean = hex.replace(/\s+/g, "").toUpperCase();
  if (clean.length % 2 !== 0) throw new Error(`Invalid hex length: ${hex}`);
  const out = new Uint8Array(clean.length / 2);
  for (let i = 0; i < out.length; i++) out[i] = parseInt(clean.slice(i * 2, i * 2 + 2), 16);
  return out;
}

function bytesEqual(data: ArrayLike<number>, address: number, expected: Uint8Array): boolean {
  if (address < 0 || address + expected.length > data.length) return false;
  for (let i = 0; i < expected.length; i++) {
    if ((data[address + i] & 0xff) !== expected[i]) return false;
  }
  return true;
}

export function getMM8GMCDTCRule(code: string): MM8GMCDTCRule | undefined {
  const key = code.toUpperCase();
  return MM8GMC_DTC_RULES.find((rule) => rule.code === key);
}

export function getMM8GMCDTCState(data: ArrayLike<number>, rule: MM8GMCDTCRule): MM8GMCDTCState {
  const expected = hexToBytes(rule.expectedHex);
  const masked = hexToBytes(rule.maskedHex);
  if (rule.address + expected.length > data.length) return "out_of_range";
  if (bytesEqual(data, rule.address, expected)) return "active";
  if (bytesEqual(data, rule.address, masked)) return "masked";
  return "mismatch";
}

export interface MM8GMCDTCChange {
  address: number;
  oldValue: number;
  newValue: number;
  code: string;
}

export interface MM8GMCDTCApplyResult {
  modifiedData: Uint8Array;
  changes: MM8GMCDTCChange[];
  codes: string[];
}

/**
 * Apply the verified registration-record mask. A record must be exactly stock
 * or already masked; any unknown byte pattern fails closed rather than being
 * overwritten.
 */
export function maskMM8GMCDTCs(data: Uint8Array, codes: readonly string[]): MM8GMCDTCApplyResult {
  const out = new Uint8Array(data);
  const changes: MM8GMCDTCChange[] = [];
  const applied: string[] = [];

  for (const code of codes) {
    const rule = getMM8GMCDTCRule(code);
    if (!rule) throw new Error(`No verified MM8GMC mask rule for ${code}`);
    const state = getMM8GMCDTCState(out, rule);
    if (state === "mismatch" || state === "out_of_range") {
      throw new Error(`${code} record at 0x${rule.address.toString(16).toUpperCase()} does not match the verified stock/masked grammar.`);
    }
    const masked = hexToBytes(rule.maskedHex);
    for (let i = 0; i < masked.length; i++) {
      const address = rule.address + i;
      const oldValue = out[address];
      const newValue = masked[i];
      if (oldValue !== newValue) {
        changes.push({ address, oldValue, newValue, code: rule.code });
        out[address] = newValue;
      }
    }
    applied.push(rule.code);
  }
  return { modifiedData: out, changes, codes: applied };
}

/**
 * Restore selected records from the immutable original project image. The
 * original must exactly match the verified stock registration bytes for every
 * selected rule; this prevents "restore" from inventing bytes on a different
 * software version.
 */
export function restoreMM8GMCDTCs(
  data: Uint8Array,
  originalData: Uint8Array,
  codes: readonly string[],
): MM8GMCDTCApplyResult {
  const out = new Uint8Array(data);
  const changes: MM8GMCDTCChange[] = [];
  const restored: string[] = [];

  for (const code of codes) {
    const rule = getMM8GMCDTCRule(code);
    if (!rule) throw new Error(`No verified MM8GMC mask rule for ${code}`);
    const expected = hexToBytes(rule.expectedHex);
    if (!bytesEqual(originalData, rule.address, expected)) {
      throw new Error(`${code} cannot be restored automatically because the project original does not match the verified stock record.`);
    }
    const state = getMM8GMCDTCState(out, rule);
    if (state === "mismatch" || state === "out_of_range") {
      throw new Error(`${code} current record is not a verified stock/masked record.`);
    }
    for (let i = 0; i < expected.length; i++) {
      const address = rule.address + i;
      const oldValue = out[address];
      const newValue = originalData[address];
      if (oldValue !== newValue) {
        changes.push({ address, oldValue, newValue, code: rule.code });
        out[address] = newValue;
      }
    }
    restored.push(rule.code);
  }
  return { modifiedData: out, changes, codes: restored };
}
