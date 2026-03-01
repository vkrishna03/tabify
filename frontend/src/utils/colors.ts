import type { StemName } from "@/types"

export const STEM_COLORS: Record<StemName, string> = {
  vocals: "var(--color-stem-vocals)",
  drums: "var(--color-stem-drums)",
  bass: "var(--color-stem-bass)",
  guitar: "var(--color-stem-guitar)",
  piano: "var(--color-stem-piano)",
  other: "var(--color-stem-other)",
}

export const STEM_CSS_CLASSES: Record<StemName, string> = {
  vocals: "text-stem-vocals",
  drums: "text-stem-drums",
  bass: "text-stem-bass",
  guitar: "text-stem-guitar",
  piano: "text-stem-piano",
  other: "text-stem-other",
}

export const STEM_BG_CLASSES: Record<StemName, string> = {
  vocals: "bg-stem-vocals",
  drums: "bg-stem-drums",
  bass: "bg-stem-bass",
  guitar: "bg-stem-guitar",
  piano: "bg-stem-piano",
  other: "bg-stem-other",
}
