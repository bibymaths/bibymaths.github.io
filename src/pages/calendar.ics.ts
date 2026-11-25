/**
 * /calendar.ics — iCalendar (RFC 5545) of every conference, and of every talk or poster linked to one (D-76).
 * All-day events (no times are stored): DTSTART;VALUE=DATE and an exclusive DTEND (the day after the last day).
 * UID: <id>@bibymaths.github.io, stable. LOCATION: venue and city only. DESCRIPTION: type and status exactly as stored.
 * A talk or poster without a conference has no date of its own and is not an event (no date is invented).
 */
import type { APIRoute } from 'astro';
import { SITE } from '../lib/site';
import { conferences, talks } from '../lib/machine';

const text = (s: string) => s.replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
const day = (iso: string) => iso.replace(/-/g, '');
const dayAfter = (iso: string) => {
  const d = new Date(`${iso}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + 1);
  return d.toISOString().slice(0, 10).replace(/-/g, '');
};
/** fold content lines at 75 octets (RFC 5545 §3.1), continuation lines start with one space */
function fold(line: string): string {
  const bytes = new TextEncoder();
  const out: string[] = [];
  let cur = '';
  for (const ch of line) {
    const limit = out.length === 0 ? 75 : 74;
    if (bytes.encode(cur + ch).length > limit) {
      out.push(cur);
      cur = ch;
    } else cur += ch;
  }
  out.push(cur);
  return out.join('\r\n ');
}

export const GET: APIRoute = async () => {
  const [confs, items] = await Promise.all([conferences(), talks()]);
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, '');
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', `PRODID:-//${new URL(SITE.url).host}//Conferences and talks//EN`, 'CALSCALE:GREGORIAN', `X-WR-CALNAME:${text(SITE.title)}: conferences and talks`];
  const event = (uid: string, start: string, end: string, summary: string, location: string, url: string, description: string) => {
    lines.push(
      'BEGIN:VEVENT',
      `UID:${uid}@${new URL(SITE.url).host}`,
      `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${day(start)}`,
      `DTEND;VALUE=DATE:${dayAfter(end)}`,
      `SUMMARY:${text(summary)}`,
      `LOCATION:${text(location)}`,
      `URL:${url}`,
      `DESCRIPTION:${text(description)}`,
      'END:VEVENT',
    );
  };
  for (const c of confs) {
    // venue and city only; a venue that already names the city is not followed by the city again
    const where = c.venue ? (c.venue.includes(c.city) ? `${c.venue}, ${c.country}` : `${c.venue}, ${c.city}, ${c.country}`) : `${c.city}, ${c.country}`;
    event(c.id, c.start_date, c.end_date ?? c.start_date, c.name, where, c.url, `Status: ${c.status}`);
    for (const t of items.filter((x) => x.conference === c.id)) {
      event(t.id, c.start_date, c.end_date ?? c.start_date, `${t.type}: ${t.title} (${c.short_name ?? c.name})`, where, t.url, `${t.type} · ${c.status}`);
    }
  }
  lines.push('END:VCALENDAR');
  return new Response(lines.map(fold).join('\r\n') + '\r\n', { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } });
};
