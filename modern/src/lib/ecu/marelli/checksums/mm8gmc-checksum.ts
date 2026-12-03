export interface MM8GMCChecksumInfo {
  result: 'OK' | 'FAIL';
  found: number;
  fixed: number;
  matched: number;
  variant: 'mm8gmc-hw550-55236518';
  storedWord: number;
  storedComplement: number;
  expectedWord: number;
  expectedComplement: number;
  checksumOffset: number;
}

export const MM8GMC_CHECKSUM_OFFSET = 0x1f0016;
const MM8GMC_CHECKSUM_FIELD_LEN = 4;
const FIELD_BYTE_SUM = 0x01fe;

function readU16BE(data: ArrayLike<number>, offset: number): number {
  return ((data[offset] << 8) | data[offset + 1]) & 0xffff;
}

export function expectedMM8GMCChecksumWord(data: ArrayLike<number>): number | null {
  if (data.length < MM8GMC_CHECKSUM_OFFSET + MM8GMC_CHECKSUM_FIELD_LEN) return null;
  let sum = 0;
  for (let i = 0; i < data.length; i++) {
    if (i >= MM8GMC_CHECKSUM_OFFSET && i < MM8GMC_CHECKSUM_OFFSET + MM8GMC_CHECKSUM_FIELD_LEN) continue;
    sum = (sum + (data[i] & 0xff)) >>> 0;
  }
  return (sum + FIELD_BYTE_SUM) & 0xffff;
}

export function verifyMM8GMCChecksum(data: ArrayLike<number>): MM8GMCChecksumInfo | null {
  const expectedWord = expectedMM8GMCChecksumWord(data);
  if (expectedWord === null) return null;
  const storedWord = readU16BE(data, MM8GMC_CHECKSUM_OFFSET);
  const storedComplement = readU16BE(data, MM8GMC_CHECKSUM_OFFSET + 2);
  const expectedComplement = expectedWord ^ 0xffff;
  const ok = storedWord === expectedWord && storedComplement === expectedComplement;
  return {
    result: ok ? 'OK' : 'FAIL',
    found: 1,
    fixed: 0,
    matched: ok ? 1 : 0,
    variant: 'mm8gmc-hw550-55236518',
    storedWord,
    storedComplement,
    expectedWord,
    expectedComplement,
    checksumOffset: MM8GMC_CHECKSUM_OFFSET,
  };
}

export function correctMM8GMCChecksum(fileData: number[]): { correctedData: number[]; info: MM8GMCChecksumInfo } | null {
  const before = verifyMM8GMCChecksum(fileData);
  if (!before) return null;
  // Match the generic checksum contract used by the editor: fixed === 0 means
  // the current bytes already validate; fixed > 0 means correction was needed.
  if (before.result === 'OK') {
    return { correctedData: [...fileData], info: { ...before, fixed: 0 } };
  }

  const expectedWord = before.expectedWord;
  const correctedData = [...fileData];
  const complement = expectedWord ^ 0xffff;
  correctedData[MM8GMC_CHECKSUM_OFFSET] = (expectedWord >>> 8) & 0xff;
  correctedData[MM8GMC_CHECKSUM_OFFSET + 1] = expectedWord & 0xff;
  correctedData[MM8GMC_CHECKSUM_OFFSET + 2] = (complement >>> 8) & 0xff;
  correctedData[MM8GMC_CHECKSUM_OFFSET + 3] = complement & 0xff;
  const verified = verifyMM8GMCChecksum(correctedData);
  if (!verified || verified.result !== 'OK') return null;
  return { correctedData, info: { ...verified, fixed: 1 } };
}
