import React, { useId, useLayoutEffect, useRef, useState } from "react";
import { addDays, CalendarSymbol, dateKey, dayLabel } from "./calendarFormat";

const weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const dayOffsets = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 };
const dayOptions = { weekday: "long", month: "long", day: "numeric", year: "numeric" };
const toDate = key => new Date(`${key}T12:00:00Z`);

export function isPortfolioDate(value) {
  if (!/^(?!0000)\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const date = toDate(value);
  return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === value;
}

function adjacentMonth(firstDay, offset) {
  const date = toDate(firstDay);
  date.setUTCMonth(date.getUTCMonth() + offset);
  return date.toISOString().slice(0, 10);
}

export default function PortfolioDateField({ label, value, onChange, disabled, invalid }) {
  const id = useId();
  const [active, setActive] = useState(null);
  const calendar = useRef(null);
  const trigger = useRef(null);
  const focusDay = useRef(false);

  useLayoutEffect(() => {
    if (focusDay.current) {
      focusDay.current = false;
      calendar.current?.querySelector(`[data-day="${active}"]`)?.focus();
    }
  }, [active]);

  function showDay(key) {
    if (!isPortfolioDate(key)) return;
    focusDay.current = true;
    setActive(key);
  }

  function close() {
    setActive(null);
    trigger.current.focus();
  }

  const open = active !== null && !disabled;
  const firstDay = open ? `${active.slice(0, 7)}-01` : null;
  const month = open ? toDate(firstDay) : null;
  const weekday = month?.getUTCDay();
  const lastDay = month ? new Date(month.setUTCMonth(month.getUTCMonth() + 1, 0)).getUTCDate() : 0;
  const previous = open && adjacentMonth(firstDay, -1);
  const next = open && adjacentMonth(firstDay, 1);

  return <div className="portfolio-date" lang="en-US"
    onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget)) setActive(null); }}
    onKeyDown={event => {
      if (open && event.key === "Escape") {
        event.preventDefault();
        close();
      }
    }}>
    <label htmlFor={id}>{label}</label>
    <div className="portfolio-date-input">
      <input id={id} type="text" autoComplete="off" placeholder="YYYY-MM-DD" maxLength={10}
        aria-required="true" aria-invalid={invalid || undefined} value={value} disabled={disabled}
        onChange={event => onChange(event.target.value)}/>
      <button ref={trigger} type="button" disabled={disabled} aria-label={`Open ${label.toLowerCase()} calendar`}
        aria-haspopup="dialog" aria-expanded={open} aria-controls={open ? `${id}-calendar` : undefined}
        onClick={() => open ? close() : showDay(isPortfolioDate(value) ? value : dateKey(Date.now()))}>
        <CalendarSymbol size={16}/>
      </button>
    </div>
    {open && <div ref={calendar} className="portfolio-date-calendar" role="dialog" id={`${id}-calendar`}
      aria-label={`${label} calendar`}>
      <div className="portfolio-date-month">
        <button type="button" aria-label="Previous month" disabled={!isPortfolioDate(previous)}
          onClick={() => setActive(previous)}><CalendarSymbol name="previous" size={16}/></button>
        <strong aria-live="polite">{dayLabel(firstDay, { month: "long", year: "numeric" })}</strong>
        <button type="button" aria-label="Next month" disabled={!isPortfolioDate(next)}
          onClick={() => setActive(next)}><CalendarSymbol name="next" size={16}/></button>
      </div>
      <div className="portfolio-date-days">
        {weekdays.map(day => <span key={day}>{day}</span>)}
        {Array.from({ length: lastDay }, (_, index) => {
          const key = addDays(firstDay, index);
          return <button key={key} type="button" data-day={key} tabIndex={active === key ? 0 : -1}
            style={index === 0 ? { gridColumnStart: weekday + 1 } : undefined}
            aria-label={dayLabel(key, dayOptions)} aria-pressed={key === value}
            onKeyDown={event => {
              const offset = dayOffsets[event.key];
              if (offset === undefined) return;
              event.preventDefault();
              showDay(addDays(key, offset));
            }}
            onClick={() => { onChange(key); close(); }}>{index + 1}</button>;
        })}
      </div>
    </div>}
  </div>;
}
