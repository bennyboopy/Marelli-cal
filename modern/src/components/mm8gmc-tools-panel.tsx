"use client";

import { useState } from "react";
import {
  ArrowLeftRight,
  CheckCircle2,
  Download,
  FlaskConical,
  Gauge,
  HelpCircle,
  RefreshCw,
  ShieldCheck,
  TriangleAlert,
  Usb,
  Wrench,
} from "lucide-react";

type ChecksumStatus = "checking" | "ok" | "bad" | "unsupported";

interface MM8GMCToolsPanelProps {
  theme: string;
  checksumStatus: ChecksumStatus;
  hasUnsavedChanges: boolean;
  isOriginalVersion: boolean;
  busy?: boolean;
  onVerifyChecksum: () => void;
  onCorrectChecksum: () => void;
  onExportFlashBin: () => void;
  onCompareOriginal: () => void;
  onOpenDTCManager: () => void;
  onOpenRearO2Preset: () => void;
  onOpenFlashManager: () => void;
  onOpenEffectTuner?: () => void;
}

export function MM8GMCToolsPanel({
  theme,
  checksumStatus,
  hasUnsavedChanges,
  isOriginalVersion,
  busy = false,
  onVerifyChecksum,
  onCorrectChecksum,
  onExportFlashBin,
  onCompareOriginal,
  onOpenDTCManager,
  onOpenRearO2Preset,
  onOpenFlashManager,
  onOpenEffectTuner,
}: MM8GMCToolsPanelProps) {
  const [showHelp, setShowHelp] = useState(false);
  const light = theme === "light";
  const border = light ? "rgba(2,132,199,.22)" : "rgba(56,189,248,.24)";
  const surface = light ? "rgba(14,165,233,.055)" : "rgba(14,165,233,.075)";
  const muted = light ? "rgba(15,23,42,.62)" : "rgba(226,232,240,.60)";
  const text = light ? "#0f172a" : "#f8fafc";

  const statusText = checksumStatus === "ok" ? "VALID"
    : checksumStatus === "bad" ? "INVALID"
      : checksumStatus === "checking" ? "CHECKING"
        : "UNSUPPORTED";
  const statusClass = checksumStatus === "ok" ? "text-emerald-500"
    : checksumStatus === "bad" ? "text-red-500"
      : "text-slate-400";

  const buttonClass = `rounded-lg border px-2 py-2 text-left transition-all disabled:opacity-40 disabled:cursor-not-allowed ${
    light ? "hover:bg-black/[0.04] border-black/10" : "hover:bg-white/[0.06] border-white/10"
  }`;

  return (
    <div className="p-2 flex-shrink-0" style={{ borderBottom: `1px solid ${light ? "rgba(0,0,0,.10)" : "rgba(255,255,255,.10)"}` }}>
      <div className="rounded-xl border overflow-hidden" style={{ borderColor: border, background: surface }}>
        <div className="px-3 py-2 flex items-center justify-between gap-2" style={{ borderBottom: `1px solid ${border}` }}>
          <div className="min-w-0">
            <div className="flex items-center gap-2 font-semibold text-xs" style={{ color: text }}>
              <Wrench className="w-3.5 h-3.5 text-sky-500" />
              8GMC Tools
            </div>
            <div className="text-[9px] mt-0.5" style={{ color: muted }}>HW550 / 55236518 • REV14</div>
          </div>
          <div className="flex items-center gap-1.5">
            <div className={`text-[10px] font-bold ${statusClass}`}>CK {statusText}</div>
            <button type="button" onClick={() => setShowHelp(v => !v)} title="How to use 8GMC Tools" className={`p-1 rounded ${light ? 'hover:bg-black/5' : 'hover:bg-white/10'}`}>
              <HelpCircle className="w-3.5 h-3.5" style={{ color: muted }} />
            </button>
          </div>
        </div>

        <div className="p-2 grid grid-cols-2 gap-1.5">
          <button className={buttonClass} onClick={onVerifyChecksum} disabled={busy}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" /> Verify Checksum
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>Read-only validation</div>
          </button>

          <button className={buttonClass} onClick={onCorrectChecksum} disabled={busy || checksumStatus === "unsupported"}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <RefreshCw className="w-3.5 h-3.5 text-cyan-500" /> Correct Checksum
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>{hasUnsavedChanges ? "Includes current edits" : "Fix integrity bytes"}</div>
          </button>

          <button className={buttonClass} onClick={onExportFlashBin} disabled={busy}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <Download className="w-3.5 h-3.5 text-blue-500" /> Export Flash BIN
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>Target + checksum preflight</div>
          </button>

          <button className={buttonClass} onClick={onCompareOriginal} disabled={busy}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <ArrowLeftRight className="w-3.5 h-3.5 text-violet-500" /> Compare to Ori
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>Current state vs original</div>
          </button>

          <button className={buttonClass} onClick={onOpenDTCManager} disabled={busy || isOriginalVersion}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <TriangleAlert className="w-3.5 h-3.5 text-amber-500" /> DTC Mask Manager
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>{isOriginalVersion ? "Create a tune version first" : "Verified 8GMC records"}</div>
          </button>

          <button className={buttonClass} onClick={onOpenRearO2Preset} disabled={busy || isOriginalVersion}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <Gauge className="w-3.5 h-3.5 text-orange-500" /> Rear O₂ + Catalyst
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>P0420 + downstream O₂ preset</div>
          </button>

          <button className={buttonClass} onClick={onOpenEffectTuner} disabled={!onOpenEffectTuner || busy || isOriginalVersion}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <FlaskConical className="w-3.5 h-3.5 text-fuchsia-500" /> Effect Tuner
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>{onOpenEffectTuner ? "Simple outcome tuning" : "Port scheduled next"}</div>
          </button>

          <button className={buttonClass} onClick={onOpenFlashManager} disabled={busy}>
            <div className="flex items-center gap-1.5 text-[10px] font-semibold" style={{ color: text }}>
              <Usb className="w-3.5 h-3.5 text-sky-500" /> MPPS Flash Manager
            </div>
            <div className="text-[8px] mt-0.5" style={{ color: muted }}>Simulator / transport discovery</div>
          </button>
        </div>

        {showHelp && (
          <div className="mx-2 mb-2 rounded-lg p-2.5 text-[9px] space-y-1" style={{ background: light ? 'rgba(15,23,42,.04)' : 'rgba(255,255,255,.045)', border: `1px solid ${light ? 'rgba(15,23,42,.10)' : 'rgba(255,255,255,.09)'}`, color: muted }}>
            <div className="font-semibold text-[10px]" style={{ color: text }}>Recommended 8GMC workflow</div>
            <div><b>1.</b> Keep <b>Ori</b> untouched; create/select a tune Version.</div>
            <div><b>2.</b> Edit REV14 maps or apply a verified DTC mask.</div>
            <div><b>3.</b> Click <b>Verify Checksum</b>. If INVALID, click <b>Correct Checksum</b>.</div>
            <div><b>4.</b> Use <b>Export Flash BIN</b> for the checksum-verified programming file.</div>
            <div><b>5.</b> Use <b>MPPS Flash Manager</b> for preflight/transport work.</div>
          </div>
        )}

        {isOriginalVersion && (
          <div className="px-3 pb-2 flex items-center gap-1.5 text-[8px]" style={{ color: muted }}>
            <CheckCircle2 className="w-3 h-3 text-emerald-500" /> Ori remains read-only. Create a new Version before applying tune/DTC changes.
          </div>
        )}
      </div>
    </div>
  );
}
