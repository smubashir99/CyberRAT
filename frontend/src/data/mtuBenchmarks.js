/**
 * CyberRAT — Irish SME benchmark data (single source of truth)
 * Author: Syed Mubashir Ahmed Hashmi (20089221)
 *
 * Source: MTU / NCSC Ireland, "SME Cyber Resilience: State of the Sector 2025"
 *         (n = 894 Irish SMEs). Sector scores from p.6, control adoption from p.5.
 *         Copied from CRAF_Master_Dataset_v1.xlsx (sheets MTU_Sector_Data and
 *         MTU_Control_Indicators). Only published figures are used here:
 *         the report does not give per-sector sample sizes or a score
 *         distribution, so the app does not show them.
 */

/** Mean cyber-resilience score (/10) for each of the 11 sectors in the report. */
export const MTU_SECTORS = [
  { sector: "ICT, Media and Telecoms",                       avg: 5.7 },
  { sector: "Tourism and Hospitality",                       avg: 4.9 },
  { sector: "Transport and Storage",                         avg: 4.7 },
  { sector: "Food and Drink Production",                     avg: 4.6 },
  { sector: "Rental, Hiring and Real Estate",                avg: 4.5 },
  { sector: "Retail",                                        avg: 4.4 },
  { sector: "Education and Training",                        avg: 4.4 },
  { sector: "Professional Services",                         avg: 3.9 },
  { sector: "Construction",                                  avg: 3.6 },
  { sector: "Craft and Design",                              avg: 3.5 },
  { sector: "Healthcare",                                    avg: 3.3 },
];

/** Unweighted mean of the 11 sector scores (47.5 / 11 = 4.32), used as the "Irish SME average". */
export const IRISH_SME_AVG = +(
  MTU_SECTORS.reduce((sum, s) => sum + s.avg, 0) / MTU_SECTORS.length
).toFixed(1);

/** Sector list for the assessment form (MTU sectors + "Other"). */
export const SECTOR_OPTIONS = [...MTU_SECTORS.map((s) => s.sector), "Other"];

/** Older sector names saved by earlier versions of the app → MTU sector. */
const LEGACY_SECTOR_NAMES = {
  "retail & e-commerce":    "Retail",
  "technology":             "ICT, Media and Telecoms",
  "education":              "Education and Training",
  "logistics & transport":  "Transport and Storage",
};

/**
 * Find the MTU benchmark for a sector name.
 * Sectors that are not in the MTU report (e.g. "Other", "Finance & Banking")
 * are compared with the Irish SME average instead.
 */
export function findSectorBenchmark(sectorName) {
  const key    = (sectorName || "").trim().toLowerCase();
  const mapped = (LEGACY_SECTOR_NAMES[key] || key).toLowerCase();
  const row    = MTU_SECTORS.find((s) => s.sector.toLowerCase() === mapped);
  return row
    ? { ...row, inReport: true }
    : { sector: "Irish SME average", avg: IRISH_SME_AVG, inReport: false };
}
