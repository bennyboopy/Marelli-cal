//! MPPS transport abstraction reserved for the real V18 USB implementation.
//!
//! The Step 4.5A commands use an in-memory simulator because the user's exact
//! MPPS V18 interface framing has not yet been captured.  Keeping the physical
//! transport behind this trait prevents device-specific USB details from
//! leaking into ECU safety/preflight logic.

pub trait MppsV18Transport {
    fn name(&self) -> &'static str;
    fn is_physical(&self) -> bool;
    fn connect(&mut self) -> Result<(), String>;
    fn disconnect(&mut self) -> Result<(), String>;
    fn read_micro(&mut self) -> Result<Vec<u8>, String>;
    fn write_micro(&mut self, image: &[u8]) -> Result<(), String>;
}

#[derive(Debug, Default)]
pub struct RealMppsV18UsbTransport;

impl MppsV18Transport for RealMppsV18UsbTransport {
    fn name(&self) -> &'static str { "MPPS V18 USB (disabled)" }
    fn is_physical(&self) -> bool { true }
    fn connect(&mut self) -> Result<(), String> {
        Err("MPPS V18 USB protocol not verified for this interface".to_string())
    }
    fn disconnect(&mut self) -> Result<(), String> { Ok(()) }
    fn read_micro(&mut self) -> Result<Vec<u8>, String> {
        Err("real MPPS V18 read is disabled until protocol verification".to_string())
    }
    fn write_micro(&mut self, _image: &[u8]) -> Result<(), String> {
        Err("real MPPS V18 write is disabled until protocol verification".to_string())
    }
}
