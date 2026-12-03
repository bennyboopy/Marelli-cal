//! Probe one raw binary through the native MM8GMC identification/detector path.
//! Usage: cargo run --example mm8gmc_probe -- /path/to/file.bin

use std::env;
use std::fs;

use zedsuite_lib::detector::{ECUIdentifier, MapDetector};

fn main() {
    let path = env::args().nth(1).expect("usage: mm8gmc_probe <raw-bin>");
    let data = fs::read(&path).expect("unable to read binary");
    let id = ECUIdentifier::identify(&data);

    println!("file: {path}");
    println!("size: {}", data.len());
    println!("manufacturer: {:?}", id.manufacturer);
    println!("ecu_type: {:?}", id.ecu_type);
    println!("variant: {:?}", id.variant);
    println!("software: {:?}", id.software_version);
    println!("hardware: {:?}", id.hardware_version);
    println!("confidence: {:.3}", id.confidence);

    let detector = MapDetector::new();
    let maps = detector.detect_maps_with_options(&data, None, false);
    println!("maps: {}", maps.len());
    for map in maps {
        println!(
            "0x{:08X} {:>5} bytes  {}",
            map.address,
            map.size,
            map.name.as_deref().unwrap_or("<unnamed>")
        );
    }
}
