//! MM8GMC HW550 / 55236518 checksum support.
//!
//! Verified against the project's stock and tuned 2 MiB images.
//! Stored field @ 0x1F0016:
//!   BE U16 checksum, followed by BE U16 one's complement.
//! The checksum word is the 16-bit sum of the complete image.  When the
//! four-byte field is excluded, the checksum contribution is invariant at
//! 0x01FE, so the correction is:
//!   word1 = (sum(image excluding field) + 0x01FE) mod 65536
//!   word2 = word1 ^ 0xFFFF

use serde::Serialize;

pub const CHECKSUM_OFFSET: usize = 0x001F_0016;
pub const CHECKSUM_FIELD_LEN: usize = 4;
const FIELD_BYTE_SUM: u32 = 0x01FE;

#[derive(Debug, Clone, Serialize)]
pub struct MM8GMCChecksumReport {
    pub supported: bool,
    pub valid: bool,
    pub stored_word: u16,
    pub stored_complement: u16,
    pub expected_word: u16,
    pub expected_complement: u16,
    pub checksum_offset: usize,
    pub full_image_sum_mod_65536: u16,
}

fn read_be_u16(data: &[u8], offset: usize) -> Option<u16> {
    let b = data.get(offset..offset + 2)?;
    Some(u16::from_be_bytes([b[0], b[1]]))
}

pub fn expected_checksum_word(data: &[u8]) -> Option<u16> {
    if data.len() < CHECKSUM_OFFSET + CHECKSUM_FIELD_LEN {
        return None;
    }
    let mut sum: u32 = 0;
    for (idx, byte) in data.iter().enumerate() {
        if (CHECKSUM_OFFSET..CHECKSUM_OFFSET + CHECKSUM_FIELD_LEN).contains(&idx) {
            continue;
        }
        sum = sum.wrapping_add(*byte as u32);
    }
    Some(((sum + FIELD_BYTE_SUM) & 0xFFFF) as u16)
}

pub fn analyze(data: &[u8]) -> MM8GMCChecksumReport {
    let stored_word = read_be_u16(data, CHECKSUM_OFFSET).unwrap_or(0);
    let stored_complement = read_be_u16(data, CHECKSUM_OFFSET + 2).unwrap_or(0);
    let expected_word = expected_checksum_word(data).unwrap_or(0);
    let expected_complement = expected_word ^ 0xFFFF;
    let full_sum = data
        .iter()
        .fold(0u32, |acc, byte| acc.wrapping_add(*byte as u32)) as u16;
    let supported = data.len() >= CHECKSUM_OFFSET + CHECKSUM_FIELD_LEN;
    let valid = supported
        && stored_word == expected_word
        && stored_complement == expected_complement;

    MM8GMCChecksumReport {
        supported,
        valid,
        stored_word,
        stored_complement,
        expected_word,
        expected_complement,
        checksum_offset: CHECKSUM_OFFSET,
        full_image_sum_mod_65536: full_sum,
    }
}

pub fn correct(data: &[u8]) -> Result<(Vec<u8>, MM8GMCChecksumReport), String> {
    let expected = expected_checksum_word(data)
        .ok_or_else(|| "image is too small for the MM8GMC checksum field".to_string())?;
    let mut corrected = data.to_vec();
    corrected[CHECKSUM_OFFSET..CHECKSUM_OFFSET + 2].copy_from_slice(&expected.to_be_bytes());
    corrected[CHECKSUM_OFFSET + 2..CHECKSUM_OFFSET + 4]
        .copy_from_slice(&(expected ^ 0xFFFF).to_be_bytes());
    let report = analyze(&corrected);
    if !report.valid {
        return Err("MM8GMC checksum correction did not verify".to_string());
    }
    Ok((corrected, report))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn correction_produces_complement_pair() {
        let mut data = vec![0u8; CHECKSUM_OFFSET + CHECKSUM_FIELD_LEN + 32];
        for (i, b) in data.iter_mut().enumerate() {
            *b = (i as u8).wrapping_mul(17).wrapping_add(3);
        }
        let (fixed, report) = correct(&data).expect("checksum correction");
        assert!(report.valid);
        assert_eq!(report.stored_complement, report.stored_word ^ 0xFFFF);
        assert_eq!(&fixed[CHECKSUM_OFFSET..CHECKSUM_OFFSET + 2], &report.stored_word.to_be_bytes());
    }
}
