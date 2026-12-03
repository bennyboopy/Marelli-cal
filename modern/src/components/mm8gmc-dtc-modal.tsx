"use client";

import { useEffect, useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  CheckCircle2,
  CircleX,
  RotateCcw,
  ShieldAlert,
  TriangleAlert,
  X,
} from "lucide-react";
import {
  getMM8GMCDTCState,
  MM8GMC_DTC_PRESETS,
  MM8GMC_DTC_RULES,
  MM8GMC_PRESERVED_UPSTREAM_DTC_CODES,
  type MM8GMCDTCChange,
} from "@/lib/ecu/marelli/mm8gmc-dtc";

interface MM8GMCDTCModalProps {
  onClose: () => void;
  theme: string;
  fileData: number[];
  originalFileData: number[];
  initialPreset?: "catalyst" | "rear_o2" | null;
  onMask: (codes: string[]) => Promise<MM8GMCDTCChange[] | void> | MM8GMCDTCChange[] | void;
  onRestore: (codes: string[]) => Promise<MM8GMCDTCChange[] | void> | MM8GMCDTCChange[] | void;
}

export function MM8GMCDTCModal({
  onClose,
  theme,
  fileData,
  originalFileData,
  initialPreset,
  onMask,
  onRestore,
}: MM8GMCDTCModalProps) {
  const light = theme === "light";
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [ack, setAck] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialPreset === "rear_o2") setSelected(new Set(MM8GMC_DTC_PRESETS.rearO2AndCatalyst));
    else if (initialPreset === "catalyst") setSelected(new Set(MM8GMC_DTC_PRESETS.catalystOnly));
  }, [initialPreset]);

  const states = useMemo(() => {
    const data = new Uint8Array(fileData);
    return new Map(MM8GMC_DTC_RULES.map(rule => [rule.code, getMM8GMCDTCState(data, rule)]));
  }, [fileData]);

  const panel = light ? "#ffffff" : "#11151d";
  const card = light ? "rgba(15,23,42,.035)" : "rgba(255,255,255,.045)";
  const border = light ? "rgba(15,23,42,.13)" : "rgba(255,255,255,.11)";
  const text = light ? "#0f172a" : "#f8fafc";
  const muted = light ? "#64748b" : "#9aa5b5";

  const setPreset = (kind: "catalyst" | "rear_o2") => {
    const list = kind === "catalyst" ? MM8GMC_DTC_PRESETS.catalystOnly : MM8GMC_DTC_PRESETS.rearO2AndCatalyst;
    setSelected(new Set(list));
    setError(null);
  };

  const toggle = (code: string) => setSelected(prev => {
    const next = new Set(prev);
    if (next.has(code)) next.delete(code); else next.add(code);
    return next;
  });

  const run = async (kind: "mask" | "restore") => {
    setError(null);
    if (selected.size === 0) { setError("Select at least one DTC record."); return; }
    if (kind === "mask" && !ack) { setError("Acknowledge race/off-road use before applying a mask."); return; }
    setBusy(true);
    try {
      const codes = Array.from(selected);
      if (kind === "mask") await onMask(codes); else await onRestore(codes);
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-[130] flex items-center justify-center p-4 backdrop-blur-sm" style={{ background: "rgba(0,0,0,.62)" }}>
      <div className="w-full max-w-5xl max-h-[92vh] rounded-2xl shadow-2xl overflow-hidden flex flex-col" style={{ background: panel, border: `1px solid ${border}`, color: text }}>
        <div className="px-5 py-4 flex items-center justify-between" style={{ borderBottom: `1px solid ${border}` }}>
          <div>
            <div className="font-semibold text-lg flex items-center gap-2"><ShieldAlert className="w-5 h-5 text-amber-500" />MM8GMC DTC Mask Manager</div>
            <div className="text-xs mt-0.5" style={{ color: muted }}>Verified registration-record masks for HW550 / 55236518 only</div>
          </div>
          <Button variant="ghost" onClick={onClose}><X className="w-4 h-4" /></Button>
        </div>

        <div className="overflow-y-auto p-5 space-y-4">
          <div className="rounded-xl p-4 text-sm flex gap-3" style={{ background: "rgba(245,158,11,.08)", border: "1px solid rgba(245,158,11,.28)" }}>
            <TriangleAlert className="w-5 h-5 text-amber-500 flex-shrink-0" />
            <div>
              <div className="font-semibold">Race / off-road workflow</div>
              <div className="text-xs mt-1" style={{ color: muted }}>Masks only the resolved 12-byte diagnostic registration records. It does not delete monitor code, alter unrelated DTCs, or touch the upstream/B1S1 O₂ faults.</div>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <Button variant="outline" onClick={() => setPreset("catalyst")}>Select P0420 only</Button>
            <Button variant="outline" onClick={() => setPreset("rear_o2")}>Select Rear O₂ + Catalyst</Button>
            <Button variant="outline" onClick={() => setSelected(new Set())}>Clear selection</Button>
          </div>

          <div className="rounded-xl overflow-hidden" style={{ border: `1px solid ${border}` }}>
            <div className="grid grid-cols-[42px_90px_100px_1fr_92px] gap-2 px-3 py-2 text-[10px] font-semibold" style={{ background: card, color: muted }}>
              <div></div><div>DTC</div><div>STATE</div><div>DESCRIPTION / ADDRESS</div><div>CONFIDENCE</div>
            </div>
            {MM8GMC_DTC_RULES.map(rule => {
              const state = states.get(rule.code) || "mismatch";
              const stateText = state === "active" ? "ACTIVE" : state === "masked" ? "MASKED" : state === "mismatch" ? "MISMATCH" : "OOR";
              const stateColor = state === "active" ? "text-emerald-500" : state === "masked" ? "text-amber-500" : "text-red-500";
              return (
                <label key={rule.code} className="grid grid-cols-[42px_90px_100px_1fr_92px] gap-2 px-3 py-3 items-start cursor-pointer" style={{ borderTop: `1px solid ${border}` }}>
                  <div><input type="checkbox" checked={selected.has(rule.code)} onChange={() => toggle(rule.code)} /></div>
                  <div className="font-mono text-sm font-semibold">{rule.code}</div>
                  <div className={`text-xs font-bold ${stateColor}`}>{stateText}</div>
                  <div>
                    <div className="text-xs">{rule.description}</div>
                    <div className="font-mono text-[10px] mt-1" style={{ color: muted }}>0x{rule.address.toString(16).toUpperCase()} • {rule.evidence}</div>
                  </div>
                  <div className="text-[10px] font-semibold">{rule.confidence}</div>
                </label>
              );
            })}
          </div>

          <div className="rounded-xl p-3 text-xs" style={{ background: card, border: `1px solid ${border}`, color: muted }}>
            Preserved upstream/B1S1 faults: <b style={{ color: text }}>{MM8GMC_PRESERVED_UPSTREAM_DTC_CODES.join(", ")}</b>. P0136 is intentionally not auto-masked because its canonical registration record is not resolved.
          </div>

          <label className="flex items-start gap-2 text-xs">
            <input type="checkbox" className="mt-0.5" checked={ack} onChange={e => setAck(e.target.checked)} />
            <span>I understand these masks are intended for non-emissions-compliant race/off-road use and want to modify the selected diagnostic registrations.</span>
          </label>

          {error && <div className="rounded-lg p-3 text-sm text-red-500 bg-red-500/10 border border-red-500/25">{error}</div>}

          <div className="flex flex-wrap gap-2 justify-end">
            <Button variant="outline" disabled={busy || selected.size === 0} onClick={() => void run("restore")}><RotateCcw className="w-4 h-4 mr-2" />Restore selected from Ori</Button>
            <Button disabled={busy || selected.size === 0 || !ack} onClick={() => void run("mask")}><CircleX className="w-4 h-4 mr-2" />Mask selected</Button>
          </div>

          <div className="text-[10px] flex items-center gap-2" style={{ color: muted }}><CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />Changes are applied to the current tune version only; run Correct Checksum or Export Flash BIN afterward.</div>
        </div>
      </div>
    </div>
  );
}
