import React from "react";
import { DesignSystem, Settings } from "../../types";
import { Stack } from "../../lib/stacks";
import UnifiedInputPane from "../unified-input/UnifiedInputPane";
import { IS_BACKEND_MISCONFIGURED } from "../../config";

interface Props {
  doCreate: (
    images: string[],
    inputMode: "image" | "video",
    textPrompt?: string,
    isAssetExtractionEnabled?: boolean
  ) => void;
  doCreateFromText: (text: string) => void;
  importFromCode: (code: string, stack: Stack) => void;
  settings: Settings;
  setSettings: React.Dispatch<React.SetStateAction<Settings>>;
  designSystems: DesignSystem[];
  onAddNewDesignSystem: () => void;
  onManageDesignSystems: () => void;
}

const StartPane: React.FC<Props> = ({
  doCreate,
  doCreateFromText,
  importFromCode,
  settings,
  setSettings,
  designSystems,
  onAddNewDesignSystem,
  onManageDesignSystems,
}) => {
  return (
    <div className="pf-fade-in flex flex-col items-center px-4 py-10 sm:py-16">
      <header className="mb-8 flex max-w-2xl flex-col items-center text-center">
        <img
          src="/favicon/pixelforge.svg"
          alt=""
          aria-hidden="true"
          className="mb-5 h-11 w-11"
        />
        <h1 className="text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">
          PixelForge
        </h1>
        <p className="mt-2 text-base text-muted-foreground sm:text-lg">
          Turn Pixels Into Production-Ready Code.
        </p>
      </header>
      {IS_BACKEND_MISCONFIGURED && (
        <div
          role="alert"
          className="mb-6 w-full max-w-4xl rounded-lg border border-red-500/40 bg-red-500/10 px-4 py-3 text-sm text-red-300"
        >
          This build has no backend configured. Set{" "}
          <code className="font-mono">VITE_HTTP_BACKEND_URL</code> to your
          backend URL in the Cloudflare Pages build variables and redeploy.
        </div>
      )}
      <UnifiedInputPane
        doCreate={doCreate}
        doCreateFromText={doCreateFromText}
        importFromCode={importFromCode}
        settings={settings}
        setSettings={setSettings}
        designSystems={designSystems}
        onAddNewDesignSystem={onAddNewDesignSystem}
        onManageDesignSystems={onManageDesignSystems}
      />
    </div>
  );
};

export default StartPane;
