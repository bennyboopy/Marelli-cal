"use client";

import { useEffect, useMemo, useState } from "react";
import { Check, XCircle, Cpu, Download, PlugZap, ShieldCheck, AlertTriangle, Unplug, Usb, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";
import { saveBytesToFile } from "@/lib/local/save-file";
import {
  connectFlashSimulator,
  disconnectFlashManager,
  getFlashCapabilities,
  getFlashLog,
  getOriginalFlashBackup,
  getFlashStatus,
  preflightFlashWrite,
  readFlashMicro,
  setFlashVoltage,
  simulateFlashWrite,
  type FlashCapabilities,
  type FlashLogEntry,
  type FlashPreflightReport,
  type FlashReadResponse,
  type FlashSessionStatus,
  type FlashWriteResponse,
} from "@/lib/local/flash-manager";

interface FlashManagerModalProps {
  onClose: () => void;
  ecuType?: string;
  hardwareVersion?: string;
  softwareVersion?: string;
  currentFileData: number[];
  originalFileData: number[];
  projectName: string;
  theme?: string;
}

function base64ToBytes(value: string): Uint8Array {
  const raw = atob(value);
  const out = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
  return out;
}

function shortHash(value?: string | null): string {
  if (!value) return "—";
  return value.length > 20 ? `${value.slice(0, 12)}…${value.slice(-8)}` : value;
}

export function FlashManagerModal({
  onClose,
  ecuType,
  hardwareVersion,
  softwareVersion,
  currentFileData,
  originalFileData,
  projectName,
  theme = "dark",
}: FlashManagerModalProps) {
  const light = theme === "light";
  const [capabilities, setCapabilities] = useState<FlashCapabilities | null>(null);
  const [status, setStatus] = useState<FlashSessionStatus | null>(null);
  const [logs, setLogs] = useState<FlashLogEntry[]>([]);
  const [readResult, setReadResult] = useState<FlashReadResponse | null>(null);
  const [preflight, setPreflight] = useState<FlashPreflightReport | null>(null);
  const [writeResult, setWriteResult] = useState<FlashWriteResponse | null>(null);
  const [voltage, setVoltage] = useState("13.5");
  const [autoChecksum, setAutoChecksum] = useState(true);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const isMM8GMC = useMemo(() => {
    const key = (ecuType || "").toUpperCase();
    return key.includes("MM8GMC") || key === "8GMC" || key === "M8GMC";
  }, [ecuType]);

  const refresh = async () => {
    try {
      const [s, l] = await Promise.all([getFlashStatus(), getFlashLog()]);
      setStatus(s);
      setLogs(l);
    } catch {
      // Fresh app state may not yet have a session. Capabilities still render.
    }
  };

  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        const caps = await getFlashCapabilities();
        if (!mounted) return;
        setCapabilities(caps);
        await refresh();
      } catch (e) {
        if (mounted) setError(String(e));
      }
    })();
    return () => { mounted = false; };
  }, []);

  const run = async (name: string, action: () => Promise<void>) => {
    setBusy(name);
    setError(null);
    try {
      await action();
      await refresh();
    } catch (e) {
      setError(String(e).replace(/^Error:\s*/, ""));
    } finally {
      setBusy(null);
    }
  };

  const connect = () => run("connect", async () => {
    const v = Number(voltage);
    if (!Number.isFinite(v)) throw new Error("Enter a valid support voltage");
    const source = originalFileData.length ? originalFileData : currentFileData;
    const next = await connectFlashSimulator(new Uint8Array(source), v);
    setStatus(next);
    setReadResult(null);
    setPreflight(null);
    setWriteResult(null);
  });

  const readMicro = () => run("read", async () => {
    const result = await readFlashMicro();
    setReadResult(result);
    setPreflight(null);
    setWriteResult(null);
  });

  const doPreflight = () => run("preflight", async () => {
    const v = Number(voltage);
    if (Number.isFinite(v)) await setFlashVoltage(v);
    const result = await preflightFlashWrite(new Uint8Array(currentFileData), autoChecksum);
    setPreflight(result);
    setWriteResult(null);
  });

  const doWrite = () => run("write", async () => {
    const result = await simulateFlashWrite(new Uint8Array(currentFileData), autoChecksum);
    setWriteResult(result);
    const again = await preflightFlashWrite(new Uint8Array(currentFileData), autoChecksum);
    setPreflight(again);
  });

  const saveBackup = () => run("save-backup", async () => {
    if (!status?.backup_available) throw new Error("Read Micro first");
    const backup = await getOriginalFlashBackup();
    const safe = projectName.replace(/[^a-z0-9._-]+/gi, "_") || "MM8GMC";
    await saveBytesToFile(base64ToBytes(backup.image_base64), `${safe}_MPPS_ORIGINAL_BACKUP.bin`);
  });

  const disconnect = () => run("disconnect", async () => {
    const next = await disconnectFlashManager();
    setStatus(next);
    setReadResult(null);
    setPreflight(null);
    setWriteResult(null);
  });

  const bg = light ? "rgba(255,255,255,0.98)" : "rgba(12,14,19,0.98)";
  const panel = light ? "rgba(0,0,0,0.035)" : "rgba(255,255,255,0.045)";
  const border = light ? "rgba(0,0,0,0.12)" : "rgba(255,255,255,0.10)";
  const muted = light ? "#596273" : "#aab2c2";

  return (
    <div className="fixed inset-0 z-[120] flex items-center justify-center p-4 backdrop-blur-sm" style={{ background: "rgba(0,0,0,0.60)" }}>
      <div className="w-full max-w-6xl max-h-[92vh] overflow-hidden rounded-2xl shadow-2xl flex flex-col" style={{ background: bg, border: `1px solid ${border}`, color: light ? "#111827" : "#f8fafc" }}>
        <div className="flex items-center justify-between px-5 py-4" style={{ borderBottom: `1px solid ${border}` }}>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-blue-500/15"><PlugZap className="w-5 h-5 text-blue-400" /></div>
            <div>
              <div className="font-semibold text-lg">MPPS V18 Flash Manager</div>
              <div className="text-xs" style={{ color: muted }}>Step 4.5A — safe simulator + MM8GMC write preflight</div>
            </div>
          </div>
          <Button variant="ghost" onClick={onClose}>Close</Button>
        </div>

        <div className="overflow-y-auto p-5 space-y-4">
          <div className="rounded-xl p-4 flex gap-3" style={{ background: "rgba(245,158,11,0.10)", border: "1px solid rgba(245,158,11,0.30)" }}>
            <AlertTriangle className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
            <div className="text-sm">
              <div className="font-semibold">Physical MPPS V18 USB writes are disabled in this build.</div>
              <div className="mt-1" style={{ color: muted }}>The complete flash workflow runs against a simulator. Real USB transport will only be enabled after the exact V18 interface command protocol is captured and verified on the spare ECU.</div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            <section className="rounded-xl p-4 space-y-3" style={{ background: panel, border: `1px solid ${border}` }}>
              <div className="font-semibold flex items-center gap-2"><Cpu className="w-4 h-4" /> Target</div>
              <div className="text-sm space-y-1">
                <div>ECU: <b>{ecuType || "Unknown"}</b></div>
                <div>HW: <b>{hardwareVersion || status?.hardware_id || "—"}</b></div>
                <div>SW: <b>{softwareVersion || status?.software_id || "—"}</b></div>
                <div>Variant: <b>{status?.variant_id || "8GMCC232"}</b></div>
              </div>
              <div className={`text-xs rounded-lg px-3 py-2 ${isMM8GMC ? "bg-emerald-500/10" : "bg-red-500/10"}`}>
                {isMM8GMC ? "MM8GMC project recognized" : "Flash Manager write path is restricted to MM8GMC"}
              </div>
            </section>

            <section className="rounded-xl p-4 space-y-3" style={{ background: panel, border: `1px solid ${border}` }}>
              <div className="font-semibold flex items-center gap-2"><Usb className="w-4 h-4" /> Transport</div>
              <div className="text-sm">{status?.connected ? status.transport : "Disconnected"}</div>
              <div className="flex items-center gap-2">
                <input className="w-24 rounded-md px-2 py-1 bg-transparent" style={{ border: `1px solid ${border}` }} value={voltage} onChange={e => setVoltage(e.target.value)} />
                <span className="text-sm">V support</span>
              </div>
              {!status?.connected ? (
                <Button className="w-full" disabled={!!busy || !isMM8GMC} onClick={connect}><PlugZap className="w-4 h-4 mr-2" />Connect simulator</Button>
              ) : (
                <Button className="w-full" variant="outline" disabled={!!busy} onClick={disconnect}><Unplug className="w-4 h-4 mr-2" />Disconnect</Button>
              )}
              <Button className="w-full" variant="outline" disabled title="Real MPPS V18 USB protocol not enabled yet"><Usb className="w-4 h-4 mr-2" />Connect real MPPS V18</Button>
            </section>

            <section className="rounded-xl p-4 space-y-3" style={{ background: panel, border: `1px solid ${border}` }}>
              <div className="font-semibold flex items-center gap-2"><ShieldCheck className="w-4 h-4" /> Session</div>
              <div className="text-sm space-y-1">
                <div>Backup: <b>{status?.backup_available ? "Captured" : "Required"}</b></div>
                <div>Writes: <b>{status?.write_count ?? 0}</b></div>
                <div>ECU SHA: <span className="font-mono text-xs">{shortHash(status?.ecu_sha256)}</span></div>
              </div>
              <Button className="w-full" variant="outline" disabled={!status?.connected || !!busy} onClick={readMicro}><Download className="w-4 h-4 mr-2" />Read Micro + create backup</Button>
              <Button className="w-full" variant="outline" disabled={!status?.backup_available || !!busy} onClick={saveBackup}>Save backup as…</Button>
            </section>
          </div>

          {readResult && (
            <div className="rounded-xl p-4 text-sm" style={{ background: panel, border: `1px solid ${border}` }}>
              <div className="font-semibold mb-2">Micro read</div>
              <div>{readResult.size.toLocaleString()} bytes • SHA256 <span className="font-mono text-xs">{readResult.sha256}</span></div>
              <div className={readResult.checksum.valid ? "text-emerald-400" : "text-red-400"}>Checksum: {readResult.checksum.valid ? "VALID" : "INVALID"}</div>
            </div>
          )}

          <section className="rounded-xl p-4 space-y-3" style={{ background: panel, border: `1px solid ${border}` }}>
            <div className="flex flex-wrap gap-3 items-center justify-between">
              <div>
                <div className="font-semibold">Write preflight</div>
                <div className="text-xs" style={{ color: muted }}>Current project binary is the candidate write image. The original project binary is used as the simulated connected ECU.</div>
              </div>
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" checked={autoChecksum} onChange={e => setAutoChecksum(e.target.checked)} />
                Auto-correct validated MM8GMC checksum
              </label>
            </div>
            <div className="flex gap-2 flex-wrap">
              <Button disabled={!status?.connected || !!busy || !isMM8GMC} onClick={doPreflight}><ShieldCheck className="w-4 h-4 mr-2" />Run preflight</Button>
              <Button disabled={!preflight?.ready || !!busy} onClick={doWrite}><Zap className="w-4 h-4 mr-2" />Simulate Write Micro</Button>
            </div>

            {preflight && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {preflight.checks.map(c => (
                  <div key={c.id} className="rounded-lg p-3 flex gap-2" style={{ border: `1px solid ${c.passed ? "rgba(16,185,129,.35)" : "rgba(239,68,68,.35)"}` }}>
                    {c.passed ? <Check className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" /> : <XCircle className="w-4 h-4 text-red-400 flex-shrink-0 mt-0.5" />}
                    <div className="min-w-0">
                      <div className="text-sm font-medium">{c.label}</div>
                      <div className="text-xs break-words" style={{ color: muted }}>{c.detail}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>

          {writeResult && (
            <section className="rounded-xl p-4" style={{ background: "rgba(16,185,129,0.08)", border: "1px solid rgba(16,185,129,0.30)" }}>
              <div className="font-semibold text-emerald-400">Simulated write verified</div>
              <div className="text-sm mt-2">{writeResult.bytes_written.toLocaleString()} bytes • read-back {writeResult.readback_verified ? "MATCH" : "FAILED"} • checksum {writeResult.checksum.valid ? "VALID" : "INVALID"}</div>
              <div className="font-mono text-xs mt-1">SHA256 {writeResult.readback_sha256}</div>
              <div className="mt-3 space-y-1 text-xs" style={{ color: muted }}>{writeResult.phases.map((p, i) => <div key={i}>✓ {p}</div>)}</div>
            </section>
          )}

          <section className="rounded-xl p-4" style={{ background: panel, border: `1px solid ${border}` }}>
            <div className="font-semibold mb-2">Protocol / operation log</div>
            <div className="max-h-44 overflow-y-auto font-mono text-xs space-y-1">
              {logs.length === 0 ? <div style={{ color: muted }}>No session log yet.</div> : logs.map(entry => (
                <div key={entry.sequence}><span style={{ color: muted }}>{String(entry.sequence).padStart(3, "0")}</span> [{entry.level}] {entry.message}</div>
              ))}
            </div>
          </section>

          {capabilities && <div className="text-xs" style={{ color: muted }}>{capabilities.note}</div>}
          {busy && <div className="text-sm text-blue-400">Working: {busy}…</div>}
          {error && <div className="rounded-lg p-3 text-sm text-red-400 bg-red-500/10 border border-red-500/30">{error}</div>}
        </div>
      </div>
    </div>
  );
}
