import { LuMousePointerClick, LuX } from "react-icons/lu";
import { useAppStore } from "../../store/app-store";

// Select-and-edit toggle in the preview toolbar, next to the device/code
// tabs — the "inspect element" spot users know from devtools. While select
// mode is on it becomes an explicit exit button.
export function SelectAndEditToolbarButton({ enabled }: { enabled: boolean }) {
  const { inSelectAndEditMode, toggleInSelectAndEditMode } = useAppStore();
  return (
    <button
      type="button"
      onClick={toggleInSelectAndEditMode}
      disabled={!enabled}
      data-testid="select-edit-toggle"
      title={
        !enabled
          ? "Select & edit is off: the preview is fully sandboxed. Enable it in Settings (less isolated)."
          : inSelectAndEditMode
          ? "Exit selection mode"
          : "Select an element in the preview to target your edit"
      }
      className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition-colors border disabled:cursor-not-allowed disabled:opacity-50 ${
        inSelectAndEditMode
          ? "bg-ember-600 border-ember-600 text-white hover:bg-ember-700"
          : "bg-white border-gray-200 text-gray-600 hover:border-ember-300 hover:text-ember-700 dark:bg-zinc-900 dark:border-zinc-700 dark:text-zinc-300 dark:hover:border-ember-500 dark:hover:text-ember-300"
      }`}
    >
      {inSelectAndEditMode ? (
        <>
          <LuX className="w-3.5 h-3.5" />
          Exit select mode
        </>
      ) : (
        <>
          <LuMousePointerClick className="w-3.5 h-3.5" />
          Select & edit
        </>
      )}
    </button>
  );
}
