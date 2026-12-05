export const OPEN_INCIDENT_LIMIT = 5;

export interface OpenIncidentSummary {
  count: number;
  capped: boolean;
  label: string;
}

export function summarizeOpenIncidents(
  fetched: number,
  limit = OPEN_INCIDENT_LIMIT
): OpenIncidentSummary {
  const capped = fetched > limit;
  const count = capped ? limit : fetched;
  const label =
    count === 0
      ? ""
      : count === 1 && !capped
        ? "1 open incident"
        : `${count}${capped ? "+" : ""} open incidents`;

  return { count, capped, label };
}
