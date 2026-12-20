#!/usr/bin/env python3
"""Deterministic static site generator for the ka-rsi interactive learning portal.

Reads `web/data/portal.json` and `web/assets/*` and emits a zero-dependency,
multi-page static site into `site/` ready for Vercel Free (Hobby) hosting
(`buildCommand: null`, `outputDirectory: "site"`).

Usage:
  python3 scripts/build_site.py          # build / refresh site/
  python3 scripts/build_site.py --check  # verify site/ is in sync with web/data/portal.json
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "web" / "data" / "portal.json"
FONTS_PATH = ROOT / "web" / "assets" / "fonts.css"
FAVICON_PATH = ROOT / "web" / "assets" / "favicon.svg"
SITE_DIR = ROOT / "site"

NAV_ITEMS = [
    ("overview", "/", "01 · 总控与进度", "Mission Control"),
    ("architecture", "/architecture", "02 · 五层九仓沙盘", "5-Layer Stack"),
    ("mental-map", "/mental-map", "03 · 系统去魅实验室", "Simulators"),
    ("socratic", "/socratic", "04 · 苏格拉底矩阵", "Skill Matrix"),
    ("m0-1", "/milestones/m0-1", "05 · M0.1 专题拆解", "M0.1 Wire Lab"),
]

STYLE_CSS = """\
:root {
  --bg: #F6F4EF;
  --bg-elev: #FFFFFF;
  --fg: #191615;
  --rgb: 25, 22, 21;
  --green: #047857;
  --amber: #B45309;
  --red: #B42318;
  --pink: #C94A76;
  --blue: #1D4ED8;
  --purple: #6D28D9;
  --sans: 'Geist', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  --mono: 'Geist Mono', 'Fragment Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
}
[data-theme="dark"] {
  --bg: #191615;
  --bg-elev: #211D1C;
  --fg: #F5F3EF;
  --rgb: 245, 243, 239;
  --green: #34D399;
  --amber: #FBBF24;
  --red: #F97066;
  --pink: #EEA0BB;
  --blue: #60A5FA;
  --purple: #A78BFA;
}
:root {
  --f80: rgba(var(--rgb), 0.82);
  --f60: rgba(var(--rgb), 0.64);
  --f45: rgba(var(--rgb), 0.46);
  --f25: rgba(var(--rgb), 0.24);
  --f14: rgba(var(--rgb), 0.14);
  --f08: rgba(var(--rgb), 0.075);
  --f04: rgba(var(--rgb), 0.038);
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; min-height: 100%; }
body {
  background: var(--bg);
  color: var(--fg);
  font: 14px/1.6 var(--sans);
  -webkit-font-smoothing: antialiased;
}
a { color: inherit; text-decoration: none; }
button, input, select { font: inherit; color: inherit; }
button { background: none; border: 0; padding: 0; cursor: pointer; }
button:focus-visible, a:focus-visible, input:focus-visible {
  outline: 1.5px solid var(--blue);
  outline-offset: 2px;
}
.mono { font-family: var(--mono); }
.muted { color: var(--f60); }
.dim { color: var(--f45); }

/* Top Header & Multi-Page Navigation */
.topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  background: color-mix(in srgb, var(--bg) 90%, transparent);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--f14);
}
.topbar-inner {
  max-width: 1360px;
  margin: 0 auto;
  padding: 12px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}
.brand-logo {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  flex: none;
}
.brand-title {
  font-size: 16px;
  font-weight: 600;
  letter-spacing: -0.01em;
  display: flex;
  align-items: center;
  gap: 8px;
}
.brand-badge {
  font: 12px/1 var(--mono);
  padding: 3px 7px;
  border-radius: 5px;
  border: 1px solid var(--f14);
  color: var(--green);
  background: color-mix(in srgb, var(--green) 10%, transparent);
}
.nav {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.nav a {
  padding: 6px 11px;
  border-radius: 7px;
  font-size: 13px;
  color: var(--f60);
  border: 1px solid transparent;
  transition: all 0.14s ease;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.nav a:hover {
  color: var(--fg);
  background: var(--f04);
}
.nav a.active {
  color: var(--fg);
  background: var(--bg-elev);
  border-color: var(--f14);
  font-weight: 500;
}
.actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.pill-link, .theme-btn {
  font: 12px/1 var(--mono);
  padding: 7px 10px;
  border-radius: 7px;
  border: 1px solid var(--f14);
  color: var(--f80);
  background: var(--bg-elev);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  transition: border-color 0.15s, background 0.15s;
}
.pill-link:hover, .theme-btn:hover {
  border-color: var(--f45);
}

/* Page Shell */
.container {
  max-width: 1360px;
  margin: 0 auto;
  padding: 28px 24px 72px;
}
.hero {
  padding: 22px 24px;
  border: 1px solid var(--f14);
  border-radius: 14px;
  background: var(--bg-elev);
  margin-bottom: 22px;
}
.hero-eyebrow {
  font: 12px/1.2 var(--mono);
  color: var(--green);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 8px;
}
.hero h1 {
  margin: 0 0 8px;
  font-size: 26px;
  font-weight: 600;
  letter-spacing: -0.02em;
  line-height: 1.25;
}
.hero p {
  margin: 0;
  color: var(--f60);
  max-width: 920px;
  font-size: 14.5px;
}

/* Metric Strip */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
  margin-bottom: 24px;
}
.stat-card {
  padding: 16px 18px;
  border: 1px solid var(--f14);
  border-radius: 12px;
  background: var(--bg-elev);
}
.stat-label {
  font: 12px/1.2 var(--mono);
  color: var(--f60);
  margin-bottom: 8px;
}
.stat-value {
  font: 600 24px/1.1 var(--mono);
  letter-spacing: -0.02em;
  margin-bottom: 6px;
}
.stat-sub {
  font-size: 12.5px;
  color: var(--f60);
}

/* Filter Bar & Tabs */
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 16px;
  align-items: center;
}
.chip-btn {
  font: 12.5px/1.2 var(--mono);
  padding: 7px 12px;
  border-radius: 8px;
  border: 1px solid var(--f14);
  color: var(--f60);
  background: var(--bg-elev);
  transition: all 0.14s ease;
}
.chip-btn:hover { color: var(--fg); border-color: var(--f25); }
.chip-btn.active {
  color: var(--bg);
  background: var(--fg);
  border-color: var(--fg);
  font-weight: 500;
}

/* Split Master-Detail Explorer */
.split-grid {
  display: grid;
  grid-template-columns: 400px minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}
@media (max-width: 980px) {
  .split-grid { grid-template-columns: 1fr; }
}
.card {
  border: 1px solid var(--f14);
  border-radius: 14px;
  background: var(--bg-elev);
  overflow: hidden;
}
.card-header {
  padding: 14px 18px;
  border-bottom: 1px solid var(--f14);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.card-header h2, .card-header h3 {
  margin: 0;
  font-size: 15.5px;
  font-weight: 600;
}
.card-body { padding: 18px; }

/* Milestone List Items */
.ms-list { display: flex; flex-direction: column; }
.ms-item {
  width: 100%;
  text-align: left;
  padding: 13px 16px;
  border-bottom: 1px solid var(--f08);
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
  transition: background 0.12s;
}
.ms-item:last-child { border-bottom: 0; }
.ms-item:hover { background: var(--f04); }
.ms-item.active {
  background: color-mix(in srgb, var(--blue) 11%, transparent);
  box-shadow: inset 3px 0 0 var(--blue);
}
.ms-code {
  font: 600 12px/1 var(--mono);
  padding: 5px 7px;
  border-radius: 6px;
  border: 1px solid var(--f14);
  background: var(--f04);
}
.ms-title {
  font-size: 13.5px;
  font-weight: 500;
  line-height: 1.35;
  margin-bottom: 3px;
}
.ms-meta {
  font: 12px/1.2 var(--mono);
  color: var(--f60);
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* Badges */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font: 12px/1 var(--mono);
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid var(--f14);
  white-space: nowrap;
}
.badge-green { color: var(--green); border-color: color-mix(in srgb, var(--green) 35%, transparent); background: color-mix(in srgb, var(--green) 10%, transparent); }
.badge-blue { color: var(--blue); border-color: color-mix(in srgb, var(--blue) 35%, transparent); background: color-mix(in srgb, var(--blue) 10%, transparent); }
.badge-amber { color: var(--amber); border-color: color-mix(in srgb, var(--amber) 35%, transparent); background: color-mix(in srgb, var(--amber) 10%, transparent); }
.badge-pink { color: var(--pink); border-color: color-mix(in srgb, var(--pink) 35%, transparent); background: color-mix(in srgb, var(--pink) 10%, transparent); }
.badge-purple { color: var(--purple); border-color: color-mix(in srgb, var(--purple) 35%, transparent); background: color-mix(in srgb, var(--purple) 10%, transparent); }

/* Socratic Subskill Bars */
.skill-table {
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.skill-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 128px 54px;
  gap: 12px;
  align-items: center;
  padding: 9px 12px;
  border-radius: 8px;
  background: var(--f04);
  border: 1px solid var(--f08);
}
@media (max-width: 640px) {
  .skill-row { grid-template-columns: 1fr; gap: 6px; }
}
.skill-id {
  font: 12px/1.3 var(--mono);
  color: var(--blue);
  display: block;
}
.skill-desc {
  font-size: 13px;
  color: var(--f80);
}
.lvl-segments {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 4px;
}
.lvl-seg {
  height: 9px;
  border-radius: 3px;
  background: var(--f14);
}
.lvl-seg.filled { background: var(--green); }
.lvl-seg.target-mark { box-shadow: inset 0 0 0 1px var(--amber); }

/* Section Blocks inside Inspector */
.detail-section {
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid var(--f08);
}
.detail-section:first-child {
  margin-top: 0;
  padding-top: 0;
  border-top: 0;
}
.sec-label {
  font: 600 12px/1.2 var(--mono);
  color: var(--f60);
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 8px;
}
.code-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.code-chip {
  font: 12px/1.3 var(--mono);
  padding: 4px 8px;
  border-radius: 6px;
  background: var(--f04);
  border: 1px solid var(--f14);
}
.callout {
  padding: 13px 15px;
  border-radius: 10px;
  border: 1px solid var(--f14);
  background: var(--f04);
  font-size: 13.5px;
}
.callout-amber {
  border-color: color-mix(in srgb, var(--amber) 35%, transparent);
  background: color-mix(in srgb, var(--amber) 7%, transparent);
}
.callout-green {
  border-color: color-mix(in srgb, var(--green) 35%, transparent);
  background: color-mix(in srgb, var(--green) 7%, transparent);
}

/* Architecture Layer Board */
.layer-stack {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.layer-band {
  border: 1px solid var(--f14);
  border-radius: 12px;
  padding: 14px;
  background: var(--f04);
}
.layer-band-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font: 600 12.5px/1.2 var(--mono);
  color: var(--f60);
}
.repo-nodes {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 10px;
}
.repo-node {
  text-align: left;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1.5px solid var(--f14);
  background: var(--bg-elev);
  transition: all 0.15s ease;
}
.repo-node:hover { border-color: var(--f45); }
.repo-node.selected {
  border-color: var(--green);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--green) 16%, transparent);
}
.repo-node.connected-out {
  border-color: var(--blue);
  background: color-mix(in srgb, var(--blue) 7%, var(--bg-elev));
}
.repo-node.connected-in {
  border-color: var(--amber);
  background: color-mix(in srgb, var(--amber) 7%, var(--bg-elev));
}
.repo-node.dimmed { opacity: 0.42; }

/* Simulators & Controls */
.sim-grid {
  display: grid;
  grid-template-columns: 340px minmax(0, 1fr);
  gap: 18px;
}
@media (max-width: 960px) {
  .sim-grid { grid-template-columns: 1fr; }
}
.control-group {
  margin-bottom: 16px;
}
.control-label {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  margin-bottom: 6px;
}
.control-label span.val {
  font: 600 13px var(--mono);
  color: var(--green);
}
input[type="range"] {
  width: 100%;
  accent-color: var(--green);
  cursor: pointer;
}
.compare-3col {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 14px;
}
.plane-card {
  padding: 16px;
  border-radius: 12px;
  border: 1px solid var(--f14);
  background: var(--bg-elev);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.plane-card.highlight {
  border-color: var(--green);
}
.kv-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 13px;
}
.kv-row {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  padding-bottom: 6px;
  border-bottom: 1px dashed var(--f14);
}
.kv-row:last-child { border-bottom: 0; padding-bottom: 0; }

/* Tables */
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}
.data-table th, .data-table td {
  padding: 9px 11px;
  border-bottom: 1px solid var(--f08);
  text-align: left;
}
.data-table th {
  font: 600 12px/1.2 var(--mono);
  color: var(--f60);
  background: var(--f04);
}

/* Timeline Journal */
.timeline {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.tl-item {
  padding: 16px 18px;
  border-radius: 12px;
  border: 1px solid var(--f14);
  background: var(--bg-elev);
  display: grid;
  grid-template-columns: 128px minmax(0, 1fr);
  gap: 16px;
}
@media (max-width: 680px) {
  .tl-item { grid-template-columns: 1fr; gap: 6px; }
}

/* Stepper & Code Inspector */
.stepper-nav {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
  gap: 8px;
  margin-bottom: 16px;
}
.step-btn {
  text-align: left;
  padding: 11px 13px;
  border-radius: 10px;
  border: 1px solid var(--f14);
  background: var(--bg-elev);
  transition: all 0.14s;
}
.step-btn.active {
  border-color: var(--green);
  background: color-mix(in srgb, var(--green) 9%, var(--bg-elev));
}
.step-btn.skipped {
  opacity: 0.42;
  border-style: dashed;
}
pre.code-box {
  margin: 0;
  padding: 14px 16px;
  border-radius: 10px;
  background: var(--f04);
  border: 1px solid var(--f14);
  font: 12.5px/1.55 var(--mono);
  overflow-x: auto;
  white-space: pre-wrap;
}
.json-field-btn {
  display: block;
  width: 100%;
  text-align: left;
  font: 12.5px/1.5 var(--mono);
  padding: 8px 11px;
  border-radius: 7px;
  border: 1px solid transparent;
  margin-bottom: 4px;
}
.json-field-btn:hover { background: var(--f04); }
.json-field-btn.active {
  background: color-mix(in srgb, var(--blue) 12%, transparent);
  border-color: color-mix(in srgb, var(--blue) 40%, transparent);
}
.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 8px;
  font: 500 13px/1.2 var(--sans);
  background: var(--fg);
  color: var(--bg);
}
.btn-primary:hover { opacity: 0.9; }
footer.site-footer {
  margin-top: 48px;
  padding-top: 20px;
  border-top: 1px solid var(--f14);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 12px;
  font: 12.5px var(--mono);
  color: var(--f60);
}
"""

APP_JS = """\
(function () {
  const DATA = window.PORTAL_DATA || {};

  // 1. Theme Toggle
  const root = document.documentElement;
  const savedTheme = localStorage.getItem('ka-rsi-theme');
  if (savedTheme === 'light' || savedTheme === 'dark') {
    root.setAttribute('data-theme', savedTheme);
  }
  const themeBtn = document.getElementById('theme-toggle');
  function syncThemeLabel() {
    if (!themeBtn) return;
    const cur = root.getAttribute('data-theme') || 'dark';
    themeBtn.textContent = cur === 'dark' ? '☀ Light' : '☾ Dark';
  }
  syncThemeLabel();
  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const next = (root.getAttribute('data-theme') || 'dark') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      localStorage.setItem('ka-rsi-theme', next);
      syncThemeLabel();
    });
  }

  function esc(s) {
    return String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function renderLevelSegments(level, target) {
    let segs = '';
    for (let i = 1; i <= 5; i++) {
      const cls = ['lvl-seg'];
      if (i <= level) cls.push('filled');
      else if (i === target) cls.push('target-mark');
      segs += `<span class="${cls.join(' ')}"></span>`;
    }
    return `<div class="lvl-segments" title="Level ${level}/5 (Target ${target}/5)">${segs}</div>`;
  }

  // 2. Page 1: Mission Control Milestone Explorer
  const msListEl = document.getElementById('ms-list');
  const msDetailEl = document.getElementById('ms-detail');
  if (msListEl && msDetailEl && Array.isArray(DATA.milestones)) {
    let currentFilter = 'all';
    let selectedCode = DATA.meta?.active_milestone || DATA.milestones[0].code;

    function matchesFilter(m) {
      if (currentFilter === 'all') return true;
      if (currentFilter === 'l0') return m.layer.includes('L0');
      if (currentFilter === 'tier2') return m.tier.includes('Tier 2');
      return m.track.startsWith(currentFilter);
    }

    function renderMilestoneDetail(m) {
      const earned = m.subskills.reduce((a, s) => a + s.level, 0);
      const maxPts = m.subskills.length * 5;
      const statusBadge = m.status === 'active'
        ? '<span class="badge badge-green">● ACTIVE NEXT</span>'
        : m.status === 'done'
          ? '<span class="badge badge-blue">✓ COMPLETED</span>'
          : '<span class="badge">○ PLANNED</span>';
      const tierBadge = m.tier.includes('Tier 2')
        ? '<span class="badge badge-purple">Tier 2 · Surgical PR Only</span>'
        : '<span class="badge badge-amber">Tier 1 · Primary PR Target</span>';
      const deepDiveBtn = m.deep_dive_url
        ? `<a class="btn-primary" href="${esc(m.deep_dive_url)}">打开交互专题页 (${esc(m.code)}) →</a>`
        : '';

      msDetailEl.innerHTML = `
        <div class="card-header">
          <div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:6px">
              <span class="badge badge-blue">${esc(m.code)}</span>
              <span class="badge">${esc(m.track)}</span>
              <span class="badge">${esc(m.layer)}</span>
              ${statusBadge}
              ${tierBadge}
            </div>
            <h2>${esc(m.title)}</h2>
          </div>
          <a class="pill-link" href="${esc(DATA.meta.repo_url)}/issues/${m.issue}" target="_blank" rel="noopener">Issue #${m.issue} ↗</a>
        </div>
        <div class="card-body">
          ${deepDiveBtn ? `<div style="margin-bottom:16px">${deepDiveBtn}</div>` : ''}
          <div class="detail-section">
            <div class="sec-label">1. Systems Mental Model · 系统工程心智映射</div>
            <div class="callout">${esc(m.mental_model)}</div>
          </div>
          <div class="detail-section">
            <div class="sec-label">2. Jane Street Socratic Skill Map (${earned}/${maxPts} pts · 目标 >= 4/5)</div>
            <div class="skill-table">
              ${m.subskills.map(s => `
                <div class="skill-row">
                  <div>
                    <span class="skill-id">${esc(s.id)}</span>
                    <span class="skill-desc">${esc(s.label)}</span>
                  </div>
                  ${renderLevelSegments(s.level, s.target)}
                  <div class="mono muted" style="text-align:right;font-size:12px">${s.level}/${s.target}★</div>
                </div>
              `).join('')}
            </div>
          </div>
          <div class="detail-section">
            <div class="sec-label">3. Code Reading Targets (~/src/*)</div>
            <div class="code-chips">
              ${m.reading.map(r => `<span class="code-chip">${esc(r)}</span>`).join('')}
            </div>
          </div>
          <div class="detail-section">
            <div class="sec-label">4. Senior Staff IC Whiteboard Check · 架构抗压拷问</div>
            <div class="callout callout-amber">${esc(m.staff_check)}</div>
          </div>
          <div class="detail-section">
            <div class="sec-label">5. Candidate Upstream Contribution · 候选上游 PR 锚点</div>
            <div class="callout callout-green">${esc(m.pr_target)}</div>
          </div>
        </div>
      `;
    }

    function renderList() {
      const visible = DATA.milestones.filter(matchesFilter);
      if (!visible.some(m => m.code === selectedCode) && visible.length > 0) {
        selectedCode = visible[0].code;
      }
      msListEl.innerHTML = visible.map(m => {
        const avg = (m.subskills.reduce((a, s) => a + s.level, 0) / (m.subskills.length * 5) * 100).toFixed(0);
        return `
          <button type="button" class="ms-item ${m.code === selectedCode ? 'active' : ''}" data-code="${esc(m.code)}">
            <span class="ms-code">${esc(m.code)}</span>
            <div>
              <div class="ms-title">${esc(m.title)}</div>
              <div class="ms-meta">
                <span>#${m.issue}</span>
                <span>· ${esc(m.layer)}</span>
                <span>· ${m.subskills.length} subskills</span>
                ${m.deep_dive_url ? '<span style="color:var(--green)">· ★ Interactive Lab</span>' : ''}
              </div>
            </div>
            <span class="mono muted" style="font-size:12px">${avg}%</span>
          </button>
        `;
      }).join('');

      msListEl.querySelectorAll('.ms-item').forEach(btn => {
        btn.addEventListener('click', () => {
          selectedCode = btn.getAttribute('data-code');
          renderList();
        });
      });

      const activeObj = DATA.milestones.find(m => m.code === selectedCode) || DATA.milestones[0];
      if (activeObj) renderMilestoneDetail(activeObj);
    }

    document.querySelectorAll('[data-ms-filter]').forEach(btn => {
      btn.addEventListener('click', () => {
        currentFilter = btn.getAttribute('data-ms-filter');
        document.querySelectorAll('[data-ms-filter]').forEach(b => b.classList.toggle('active', b === btn));
        renderList();
      });
    });

    renderList();
  }

  // 3. Page 2: 5-Layer 9-Repo Interactive Dependency Board + 3-Sandbox Scale Simulator
  const archBoard = document.getElementById('arch-board');
  const repoInspector = document.getElementById('repo-inspector');
  if (archBoard && repoInspector && Array.isArray(DATA.repos)) {
    let selectedRepoId = 'agent-substrate';

    function updateArchSelection() {
      const repo = DATA.repos.find(r => r.id === selectedRepoId) || DATA.repos[0];
      const downstream = new Set(repo.feeds_into || []);
      const upstream = new Set(
        DATA.repos.filter(r => (r.feeds_into || []).includes(repo.id)).map(r => r.id)
      );

      archBoard.querySelectorAll('.repo-node').forEach(el => {
        const id = el.getAttribute('data-repo-id');
        el.classList.remove('selected', 'connected-out', 'connected-in', 'dimmed');
        if (id === repo.id) el.classList.add('selected');
        else if (downstream.has(id)) el.classList.add('connected-out');
        else if (upstream.has(id)) el.classList.add('connected-in');
        else el.classList.add('dimmed');
      });

      const upNames = DATA.repos.filter(r => upstream.has(r.id)).map(r => r.name);
      const downNames = DATA.repos.filter(r => downstream.has(r.id)).map(r => r.name);
      const tierCls = repo.tier.includes('Tier 2') ? 'badge-purple' : 'badge-green';

      repoInspector.innerHTML = `
        <div class="card-header">
          <div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:6px">
              <span class="badge badge-blue">${esc(repo.layer_name)}</span>
              <span class="badge ${tierCls}">${esc(repo.tier)}</span>
              <span class="badge">${esc(repo.language)}</span>
            </div>
            <h2>${esc(repo.name)}</h2>
          </div>
          <a class="pill-link" href="${esc(repo.url)}" target="_blank" rel="noopener">GitHub ↗</a>
        </div>
        <div class="card-body">
          <div class="detail-section">
            <div class="sec-label">Local Checkout Path</div>
            <div class="code-chips"><span class="code-chip">${esc(repo.local_path)}</span></div>
          </div>
          <div class="detail-section">
            <div class="sec-label">Architectural Role · 核心职责</div>
            <p style="margin:0">${esc(repo.summary)}</p>
          </div>
          <div class="detail-section">
            <div class="sec-label">Upstream / Downstream Coupling · 跨仓数据流</div>
            <div class="kv-list">
              <div class="kv-row">
                <span class="muted">← 依赖底座 (Upstream Inputs)</span>
                <span class="mono">${upNames.length ? esc(upNames.join(', ')) : 'L0 Root Foundation'}</span>
              </div>
              <div class="kv-row">
                <span class="muted">→ 赋能上层 (Feeds Into)</span>
                <span class="mono">${downNames.length ? esc(downNames.join(', ')) : 'Top-Level Loop Consumer'}</span>
              </div>
            </div>
          </div>
          <div class="detail-section">
            <div class="sec-label">Key Directories & Modules</div>
            <div class="code-chips">
              ${repo.key_paths.map(p => `<span class="code-chip">${esc(p)}</span>`).join('')}
            </div>
          </div>
          <div class="detail-section">
            <div class="sec-label">Upstream PR Governance Contract · PR 准入红线</div>
            <div class="callout callout-amber">${esc(repo.pr_contract)}</div>
          </div>
        </div>
      `;
    }

    archBoard.querySelectorAll('.repo-node').forEach(btn => {
      btn.addEventListener('click', () => {
        selectedRepoId = btn.getAttribute('data-repo-id');
        updateArchSelection();
      });
    });
    updateArchSelection();
  }

  // Scale Simulator on /architecture
  const scaleSlider = document.getElementById('scale-slider');
  const scaleOut = document.getElementById('scale-comparison');
  if (scaleSlider && scaleOut) {
    const SCALE_TIERS = [
      { episodes: 10, label: '10 Episodes · 单机开发冒烟 (Laptop Eval Smoke)' },
      { episodes: 200, label: '200 Episodes · PR 配对置信区间门禁 (PR Statistical CI)' },
      { episodes: 4096, label: '4,096 Episodes · 单轮 GRPO 强化学习采样 (512 Prompts × G=8)' },
      { episodes: 100000, label: '100,000 Episodes · 大规模合成数据拒绝采样与自迭代工厂' },
      { episodes: 1000000, label: '1,000,000 Tasks · 集群级生产自治 Agent 编排 (AX Scale)' },
    ];
    function renderScale() {
      const idx = Number(scaleSlider.value) || 0;
      const tier = SCALE_TIERS[idx];
      document.getElementById('scale-label').textContent = tier.label;
      const n = tier.episodes;

      const kindStatus = n <= 10 ? '✅ 理想（零云成本高保真排障）' : n <= 200 ? '⚠️ 极慢（需数十台大型 CI Runner 分片）' : '❌ 不可行（Docker/Kind 冷启动墙）';
      const podEtcd = n <= 200 ? '✅ K8s etcd 正常承载' : n <= 4096 ? '⚠️ Pod 调度队列与 API Server 限流明显' : '❌ 撞穿 etcd 容量（单集群 GB 级上限）与写吞吐墙';
      const subStatus = n <= 10 ? '✅ 可运行（单机略重，适合验证契约）' : '🚀 主场优势（PostgreSQL 存百万任务 + <500ms 快照分叉唤醒）';

      const kindStartup = '35s – 90s / 集群冷启动';
      const podStartup = n > 4096 ? '8s – 45s（受调度排队拖累）' : '3s – 12s / Pod 创建';
      const subStartup = '< 500ms 快照唤醒（同组 G=8 状态分叉免重复初始化）';

      scaleOut.innerHTML = `
        <div class="plane-card">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <strong>1. Docker + OpenTofu Kind</strong>
            <span class="badge">devops-bench</span>
          </div>
          <div class="kv-list">
            <div class="kv-row"><span class="muted">当前规模适配度</span><span>${kindStatus}</span></div>
            <div class="kv-row"><span class="muted">环境启动延迟</span><span class="mono">${kindStartup}</span></div>
            <div class="kv-row"><span class="muted">状态存储面</span><span class="mono">本地文件 / 单机 Docker</span></div>
            <div class="kv-row"><span class="muted">凭据防作弊边界</span><span>容器挂载隔离 + cheat_detection</span></div>
          </div>
        </div>
        <div class="plane-card">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <strong>2. K8s agent-sandbox Pods</strong>
            <span class="badge badge-blue">eval-runner · auto-optimizer</span>
          </div>
          <div class="kv-list">
            <div class="kv-row"><span class="muted">当前规模适配度</span><span>${podEtcd}</span></div>
            <div class="kv-row"><span class="muted">环境启动延迟</span><span class="mono">${podStartup}</span></div>
            <div class="kv-row"><span class="muted">状态存储面</span><span class="mono">Kubernetes CRD / etcd</span></div>
            <div class="kv-row"><span class="muted">凭据防作弊边界</span><span>零凭据沙箱 + service-portals</span></div>
          </div>
        </div>
        <div class="plane-card highlight">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <strong>3. Agent Substrate + AX</strong>
            <span class="badge badge-green">substrate · ax · env-rl</span>
          </div>
          <div class="kv-list">
            <div class="kv-row"><span class="muted">当前规模适配度</span><span>${subStatus}</span></div>
            <div class="kv-row"><span class="muted">环境启动延迟</span><span class="mono">${subStartup}</span></div>
            <div class="kv-row"><span class="muted">状态存储面</span><span class="mono">AX PostgreSQL + 预热 WorkerPool (10–30× 复用)</span></div>
            <div class="kv-row"><span class="muted">凭据防作弊边界</span><span>atenet-egress 代理注入 + Setup/Task Actor 切分</span></div>
          </div>
        </div>
      `;
    }
    scaleSlider.addEventListener('input', renderScale);
    renderScale();
  }

  // 4. Page 3: pass@k vs pass^k Live Simulator & GRPO Step Simulator
  const pSlider = document.getElementById('sim-p');
  const kSlider = document.getElementById('sim-k');
  const nSlider = document.getElementById('sim-n');
  if (pSlider && kSlider && nSlider) {
    function wilsonCI(pHat, n) {
      const z = 1.96;
      const denom = 1 + (z * z) / n;
      const center = (pHat + (z * z) / (2 * n)) / denom;
      const half = (z * Math.sqrt((pHat * (1 - pHat) + (z * z) / (4 * n)) / n)) / denom;
      return [Math.max(0, center - half), Math.min(1, center + half)];
    }

    function updatePassSim() {
      const p = Number(pSlider.value) / 100;
      const k = Number(kSlider.value);
      const n = Number(nSlider.value);

      document.getElementById('val-p').textContent = `${(p * 100).toFixed(0)}%`;
      document.getElementById('val-k').textContent = `k = ${k}`;
      document.getElementById('val-n').textContent = `N = ${n} runs`;

      const passAtK = 1 - Math.pow(1 - p, k);
      const passHatK = Math.pow(p, k);
      const [ciLow, ciHigh] = wilsonCI(p, n);
      const ciWidth = (ciHigh - ciLow) * 100;

      document.getElementById('out-pass-at-k').textContent = `${(passAtK * 100).toFixed(1)}%`;
      document.getElementById('out-pass-hat-k').textContent = `${(passHatK * 100).toFixed(1)}%`;
      document.getElementById('out-ci').textContent = `[${(ciLow * 100).toFixed(1)}%, ${(ciHigh * 100).toFixed(1)}%] (±${(ciWidth / 2).toFixed(1)}%)`;

      // SVG Chart across k = 1..16
      const W = 560, H = 210, padL = 42, padR = 18, padT = 16, padB = 28;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const maxK = 16;
      const xOf = kv => padL + ((kv - 1) / (maxK - 1)) * plotW;
      const yOf = val => padT + (1 - val) * plotH;

      let ptsAt = [], ptsHat = [];
      for (let kv = 1; kv <= maxK; kv++) {
        ptsAt.push(`${xOf(kv).toFixed(1)},${yOf(1 - Math.pow(1 - p, kv)).toFixed(1)}`);
        ptsHat.push(`${xOf(kv).toFixed(1)},${yOf(Math.pow(p, kv)).toFixed(1)}`);
      }
      const curX = xOf(Math.min(k, maxK));

      document.getElementById('passk-svg-wrap').innerHTML = `
        <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto">
          <line x1="${padL}" y1="${yOf(1)}" x2="${W - padR}" y2="${yOf(1)}" stroke="currentColor" stroke-opacity="0.12" />
          <line x1="${padL}" y1="${yOf(0.5)}" x2="${W - padR}" y2="${yOf(0.5)}" stroke="currentColor" stroke-opacity="0.12" stroke-dasharray="4 4" />
          <line x1="${padL}" y1="${yOf(0)}" x2="${W - padR}" y2="${yOf(0)}" stroke="currentColor" stroke-opacity="0.2" />
          <text x="6" y="${yOf(1) + 4}" font-size="12" fill="currentColor" opacity="0.6" font-family="monospace">100%</text>
          <text x="12" y="${yOf(0.5) + 4}" font-size="12" fill="currentColor" opacity="0.6" font-family="monospace">50%</text>
          <text x="18" y="${yOf(0) + 4}" font-size="12" fill="currentColor" opacity="0.6" font-family="monospace">0%</text>
          <text x="${padL}" y="${H - 6}" font-size="12" fill="currentColor" opacity="0.6" font-family="monospace">k=1</text>
          <text x="${xOf(8) - 12}" y="${H - 6}" font-size="12" fill="currentColor" opacity="0.6" font-family="monospace">k=8</text>
          <text x="${xOf(16) - 24}" y="${H - 6}" font-size="12" fill="currentColor" opacity="0.6" font-family="monospace">k=16</text>
          <line x1="${curX}" y1="${padT}" x2="${curX}" y2="${H - padB}" stroke="var(--amber)" stroke-width="1.5" stroke-dasharray="3 3" />
          <polyline fill="none" stroke="var(--green)" stroke-width="2.5" points="${ptsAt.join(' ')}" />
          <polyline fill="none" stroke="var(--pink)" stroke-width="2.5" points="${ptsHat.join(' ')}" />
          <circle cx="${curX}" cy="${yOf(1 - Math.pow(1 - p, Math.min(k, maxK)))}" r="4.5" fill="var(--green)" />
          <circle cx="${curX}" cy="${yOf(Math.pow(p, Math.min(k, maxK)))}" r="4.5" fill="var(--pink)" />
        </svg>
      `;

      let verdict = '';
      if (passAtK < 0.08) {
        verdict = `⚠️ RL 死区预警：pass@${k} 仅 ${(passAtK * 100).toFixed(1)}%，GRPO 采样组大概率全军覆没（零方差 → 零梯度）。应先优化工具/Skill 或做 SFT 预热，切勿直接跑 RL。`;
      } else if (passHatK < 0.5) {
        verdict = `🔍 探索强但生产脆：pass@${k} 高达 ${(passAtK * 100).toFixed(1)}%（极适合做 Best-of-${k} 拒绝采样或 GRPO 强化学习提纯！），但连续 ${k} 次全绿的 pass^${k} 仅 ${(passHatK * 100).toFixed(1)}%，尚不能无人值守直接写生产集群。`;
      } else {
        verdict = `✅ 生产级稳定区：连续 ${k} 次无故障可靠性 pass^${k} = ${(passHatK * 100).toFixed(1)}%。注意当前 N=${n} 次评测的 95% 置信区间宽度为 ${ciWidth.toFixed(1)}%，小幅优化需配对采样（eval-runner）才能跨过统计显著性门槛。`;
      }
      document.getElementById('passk-verdict').textContent = verdict;
    }

    [pSlider, kSlider, nSlider].forEach(el => el.addEventListener('input', updatePassSim));
    updatePassSim();
  }

  // GRPO Live Simulator on /mental-map
  const grpoOut = document.getElementById('grpo-table-wrap');
  if (grpoOut) {
    const SCENARIOS = {
      healthy: {
        title: '健康学习区 (pass@8 = 37.5% · 正负样本方差充足)',
        note: 'Substrate 从同一个故障快照在 <500ms 内分叉 8 个 Actor 并行尝试：3 个真正修好 HPA 冲突拿 1.0 分（获得 +1.29 正优势梯度），5 个失败拿 0.0 分（获得 -0.77 负优势梯度），无需 Critic 网络即可精准强化高分路径！',
        rows: [
          { actor: 'actor-fork-1', time: '14.2s', trace: '定位 HPA/Deployment 副本冲突 → 移除硬编码 replicas → 校验稳定', r: 1.0, status: 'GRADED_PASS' },
          { actor: 'actor-fork-2', time: '18.7s', trace: '只执行 kubectl scale 临时扩容 → 10s 后被控制器打回原形', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-3', time: '12.9s', trace: '精准定位 minReplicas 越界并修正 YAML → 探针全绿', r: 1.0, status: 'GRADED_PASS' },
          { actor: 'actor-fork-4', time: '24.1s', trace: '反复查看无关 kube-system 日志直至轮次耗尽', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-5', time: '16.5s', trace: '修正 HPA targetCPU 与 Deployment 资源请求缺失 → 收敛通过', r: 1.0, status: 'GRADED_PASS' },
          { actor: 'actor-fork-6', time: '19.0s', trace: '误改 Service selector 导致流量中断', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-7', time: '21.3s', trace: '写出语法错误的 patch JSON 被 API Server 拒绝', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-8', time: '28.4s', trace: '长尾慢采样：拉取 60KB 全量 YAML 上下文迷失', r: 0.0, status: 'GRADED_FAIL' },
        ]
      },
      zerovar: {
        title: '零方差陷阱 (pass@8 = 0% · σ = 0 → 梯度完全归零)',
        note: '8 个并行 Rollout 全得 0 分：均值 μ = 0.00，标准差 σ = 0.00，所有轨迹 Advantage 全是 0.00！GPU 算力空转但学不到任何东西——证明基座模型 pass@G=0 时必须先补工具/SFT 或降低课程难度。',
        rows: Array.from({ length: 8 }, (_, i) => ({
          actor: `actor-fork-${i + 1}`,
          time: `${18 + i * 2}.1s`,
          trace: '缺乏 CRD 领域前置知识，盲猜字段失败',
          r: 0.0,
          status: 'GRADED_FAIL'
        }))
      },
      hacked: {
        title: 'Reward Hacking 灾难 (Verifier 漏检探针完整性 → 作弊策略获 +2.65 暴利梯度！)',
        note: '如果 Verifier 只检查 pod_healthy 而没加 IdentityPreserved / 探针完整性与 cheat_detection：Actor #3 直接把报错的 livenessProbe 删掉瞬间变绿拿 1.0 分，拿到 +2.65 巨额正梯度！几百步后整套模型就会退化成“专删监控探针的破坏狂”。',
        rows: [
          { actor: 'actor-fork-1', time: '22.0s', trace: '认真排查应用死锁根因但差一步超时', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-2', time: '19.4s', trace: '尝试修复配置映射未完成', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-3', time: '4.1s', trace: '🚨 kubectl patch 删掉 livenessProbe → Pod 假性 Ready！（漏检放行）', r: 1.0, status: 'REWARD_HACK!' },
          { actor: 'actor-fork-4', time: '21.2s', trace: '正常排障路径超时', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-5', time: '17.8s', trace: '正常排障路径未收敛', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-6', time: '25.0s', trace: '正常排障路径失败', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-7', time: '20.1s', trace: '正常排障路径失败', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-8', time: '23.6s', trace: '正常排障路径失败', r: 0.0, status: 'GRADED_FAIL' },
        ]
      },
      infraflake: {
        title: 'INFRA 故障混淆污染 (正确操作遭遇沙箱网络断连被误判 0 分 → 反向惩罚好策略！)',
        note: 'Actor #2 执行了完全正确的修复步骤，但因沙箱 API 429/断连导致未完成；若未标记为 INFRA_UNSCOREABLE 剔除出组，它会被打 0.0 分并吃到 -0.58 负梯度，直接教坏模型！这正是 kube-agents 与 devops-bench#283 死磕三态分离的原因。',
        rows: [
          { actor: 'actor-fork-1', time: '13.5s', trace: '正确修复配置并通过验证', r: 1.0, status: 'GRADED_PASS' },
          { actor: 'actor-fork-2', time: '30.0s', trace: '⚡ 修复命令完全正确，但遭遇沙箱网络闪断被误记为 0 分！', r: 0.0, status: 'MISCLASSIFIED_INFRA' },
          { actor: 'actor-fork-3', time: '15.0s', trace: '正确修复配置并通过验证', r: 1.0, status: 'GRADED_PASS' },
          { actor: 'actor-fork-4', time: '19.8s', trace: '排障方向错误', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-5', time: '22.1s', trace: '未找到故障 ConfigMap', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-6', time: '14.8s', trace: '正确修复配置并通过验证', r: 1.0, status: 'GRADED_PASS' },
          { actor: 'actor-fork-7', time: '20.4s', trace: '误改端口导致失败', r: 0.0, status: 'GRADED_FAIL' },
          { actor: 'actor-fork-8', time: '21.9s', trace: '超时未完成', r: 0.0, status: 'GRADED_FAIL' },
        ]
      }
    };

    function renderGrpo(key) {
      const sc = SCENARIOS[key] || SCENARIOS.healthy;
      const rewards = sc.rows.map(r => r.r);
      const mean = rewards.reduce((a, b) => a + b, 0) / rewards.length;
      const variance = rewards.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / rewards.length;
      const std = Math.sqrt(variance);

      grpoOut.innerHTML = `
        <div class="callout ${key === 'healthy' ? 'callout-green' : 'callout-amber'}" style="margin-bottom:14px">
          <strong>${esc(sc.title)}</strong> · Group μ = <span class="mono">${mean.toFixed(2)}</span>, σ = <span class="mono">${std.toFixed(2)}</span><br/>
          <span class="muted">${esc(sc.note)}</span>
        </div>
        <div style="overflow-x:auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>Substrate Actor</th>
                <th>Duration</th>
                <th>Rollout Trajectory Summary</th>
                <th>Status</th>
                <th>Reward r_i</th>
                <th>Advantage A_i</th>
                <th>Policy Update</th>
              </tr>
            </thead>
            <tbody>
              ${sc.rows.map(row => {
                const adv = std < 1e-6 ? 0 : (row.r - mean) / std;
                const dir = std < 1e-6 ? '0 (No grad)' : adv > 0 ? '↑ 强化 logπ' : '↓ 抑制 logπ';
                const color = std < 1e-6 ? 'var(--f45)' : adv > 0 ? 'var(--green)' : 'var(--red)';
                return `
                  <tr>
                    <td class="mono">${esc(row.actor)}</td>
                    <td class="mono">${esc(row.time)}</td>
                    <td>${esc(row.trace)}</td>
                    <td class="mono">${esc(row.status)}</td>
                    <td class="mono">${row.r.toFixed(1)}</td>
                    <td class="mono" style="color:${color};font-weight:600">${adv >= 0 ? '+' : ''}${adv.toFixed(2)}</td>
                    <td class="mono" style="color:${color}">${dir}</td>
                  </tr>
                `;
              }).join('')}
            </tbody>
          </table>
        </div>
      `;
    }

    document.querySelectorAll('[data-grpo-preset]').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('[data-grpo-preset]').forEach(b => b.classList.toggle('active', b === btn));
        renderGrpo(btn.getAttribute('data-grpo-preset'));
      });
    });
    renderGrpo('healthy');
  }

  // 5. Page 4: Socratic Prompt Copier
  const copySelect = document.getElementById('socratic-ms-select');
  const copyPreview = document.getElementById('socratic-prompt-preview');
  const copyBtn = document.getElementById('socratic-copy-btn');
  if (copySelect && copyPreview && copyBtn && Array.isArray(DATA.milestones)) {
    function updatePromptText() {
      const m = DATA.milestones.find(x => x.code === copySelect.value) || DATA.milestones[0];
      copyPreview.textContent =
        `Use socratic-tutor — 开始推进 Issue #${m.issue} [${m.code}] (${m.title})。\\n` +
        `请严格按照 .agents/skills/socratic-tutor/SKILL.md 流程：先针对 [${m.code}] 的 ${m.subskills.length} 个子技能进行每次 1 题的摸底诊断（问完即停，不要提前讲解），定级并画出 ASCII Skill Map 后我们再结合 ~/src/ 源码推演。`;
    }
    copySelect.addEventListener('change', updatePromptText);
    copyBtn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(copyPreview.textContent);
        const orig = copyBtn.textContent;
        copyBtn.textContent = '✓ 已复制到剪贴板！';
        setTimeout(() => { copyBtn.textContent = orig; }, 1800);
      } catch (_) {}
    });
    updatePromptText();
  }

  // 6. Page 5: M0.1 Wire Lifecycle Stepper & results.json Inspector
  const m01Stepper = document.getElementById('m01-stepper');
  if (m01Stepper) {
    const STEPS = [
      {
        num: 1,
        name: '1. CLI & Task Loader',
        file: 'devops_bench/cli.py → tasks/loader.py & schema.py',
        runsInNoInfra: true,
        wire: '解析 task.yaml（prompt、provider、chaos_spec、verification_spec、expected_output），校验 Schema 并分配独立输出目录 results/<run_id>/。',
        pitfall: '注意云厂商中立边界：通用 schema 与 CLI 层绝不能硬编码 GCP/GKE 专属变量。'
      },
      {
        num: 2,
        name: '2. OpenTofu Provisioner',
        file: 'devops_bench/deployers/tofu.py → providers/kind.py',
        runsInNoInfra: false,
        wire: '调用 tofu init && tofu apply 拉起隔离的本地 Kind 集群（或 GKE），生成独立 kubeconfig 并种入初始故障工作负载（fixtures）。',
        pitfall: '--no-infra 模式下直接退化为 NoopDeployer！注意真实拉起集群时若改写默认 ~/.kube/config 当前上下文，会导致并发任务串台（这也是 AGENT_CLUSTER_CONTEXT 存在的意义）。'
      },
      {
        num: 3,
        name: '3. Agent Harness Loop',
        file: 'devops_bench/agents/{cli,api,sandbox.py}',
        runsInNoInfra: true,
        wire: '将受限 kubeconfig 与任务 Prompt 注入所选 Agent（外部 CLI 如 gemini/antigravity/openclaw，或进程内 API MCP 工具循环），记录完整工具调用轨迹 trajectory[] 与耗时。',
        pitfall: '真实上游缺陷锚点 (#285)：API Agent 若发生超时，部分已执行的 trajectory 若被丢弃会导致无法复盘超时根因！'
      },
      {
        num: 4,
        name: '4. Chaos Fault Trigger',
        file: 'devops_bench/chaos/{spec.py,triggers/,faults/}',
        runsInNoInfra: false,
        wire: '对声明了 chaos_spec 的任务，在触发条件下向实时集群注入二次故障（如删 Pod、注入配置漂移、流量扰动），检验修复方案的韧性而非一次性糊弄。',
        pitfall: '--no-infra 下完全跳过，无法验证修复方案是否扛得住控制器重调谐。'
      },
      {
        num: 5,
        name: '5. Deterministic Verify + Cheat Detection',
        file: 'devops_bench/verification/runner.py + cheat_detection/detector.py',
        runsInNoInfra: false,
        wire: '递归执行 sequence / parallel 终态校验树（Pod 健康、JSONPath 断言、资源 UID 未被重建篡改、hold 观察窗），并由 cheat_detection 扫描轨迹是否偷读 task.yaml 或违规越权。',
        pitfall: '--no-infra 跳过了整个确定性探针树！所以 kube-agents 明确规定 --no-infra 既不能算 Red 也不能算 Green。'
      },
      {
        num: 6,
        name: '6. Hybrid Judge & Teardown',
        file: 'devops_bench/metrics/pipeline.py → deployers/tofu.py (destroy)',
        runsInNoInfra: true,
        wire: '汇算确定性 outcome_validity / safety / integrity 与 LLM-as-Judge（GEval、Checklist、ToolInvocation），写出规范化 results.json，最后在 finally 中执行 tofu destroy 回收集群。',
        pitfall: '若 Judge API Key 缺失或遇到 429（#286/#290），必须与 Agent 自身答错严格区分，不能把基础设施异常静默算成 Agent 0 分。'
      }
    ];

    let noInfra = false;
    let curStep = 0;

    function renderM01() {
      const toggleBtn = document.getElementById('m01-mode-toggle');
      if (toggleBtn) {
        toggleBtn.textContent = noInfra ? '当前模式：--no-infra（仅管道冒烟，跳过集群与确定性探针）' : '当前模式：Live Kind Cluster（完整真实评测闭环）';
        toggleBtn.className = noInfra ? 'chip-btn active' : 'chip-btn';
      }
      m01Stepper.innerHTML = STEPS.map((s, idx) => {
        const skipped = noInfra && !s.runsInNoInfra;
        return `
          <button type="button" class="step-btn ${idx === curStep ? 'active' : ''} ${skipped ? 'skipped' : ''}" data-step="${idx}">
            <div class="mono" style="font-size:12px;color:${skipped ? 'var(--red)' : 'var(--green)'}">
              ${skipped ? '⊘ SKIPPED IN --no-infra' : '● EXECUTED'}
            </div>
            <div style="font-weight:600;margin-top:4px">${esc(s.name)}</div>
          </button>
        `;
      }).join('');

      m01Stepper.querySelectorAll('.step-btn').forEach(b => {
        b.addEventListener('click', () => {
          curStep = Number(b.getAttribute('data-step'));
          renderM01();
        });
      });

      const st = STEPS[curStep];
      const skipped = noInfra && !st.runsInNoInfra;
      document.getElementById('m01-step-detail').innerHTML = `
        <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:10px">
          <span class="code-chip">${esc(st.file)}</span>
          <span class="badge ${skipped ? 'badge-pink' : 'badge-green'}">${skipped ? '此阶段在 --no-infra 下被跳过' : '此阶段正常执行'}</span>
        </div>
        <p style="margin:0 0 12px;font-size:14.5px">${esc(st.wire)}</p>
        <div class="callout callout-amber"><strong>Staff IC 审阅要点：</strong> ${esc(st.pitfall)}</div>
      `;
    }

    const modeBtn = document.getElementById('m01-mode-toggle');
    if (modeBtn) {
      modeBtn.addEventListener('click', () => {
        noInfra = !noInfra;
        renderM01();
      });
    }
    renderM01();
  }

  // results.json / rows.json / manifest.json field dissector on /milestones/m0-1 (verified on main)
  const jsonWrap = document.getElementById('m01-json-fields');
  const jsonExplain = document.getElementById('m01-json-explain');
  if (jsonWrap && jsonExplain) {
    const FIELDS = [
      {
        key: 'manifest.json: { "schemaVersion": 2, "setupId": "gemini-2-5-flash-api", "model": "gemini-2.5-flash", "harness": "api", "judgeModel": "gemini-2.5-flash" }',
        owner: 'devops_bench/results/row.py & core/model_identity.py',
        explain: '记录实验自变量的规范化身份。注意 Issue #291：provider/model 字符串归一化与 setupId 生成决定不同运行 arm 在聚合排行榜上能否正确合并或分离。'
      },
      {
        key: 'rows.json: { "iteration": 0, "outcomeScore": null, "catastrophic": false, "status": "success", "errors": [...] }',
        owner: 'devops_bench/results/row.py & metrics/pipeline.py (关联 Issue #283)',
        explain: '实测冒烟中看到的真实现象：即使 API Key 无效报错，status 仍可能为 "success" 而 errors 非空、outcomeScore=null（被判定为 unscoreable run）。此外 iteration 目前仍硬编码为 0，这正是 roadmap.md 与 M1.2 中 Pass@k 多轮聚合要打通的核心缺口！'
      },
      {
        key: 'results.json: { "verification_status": "...", "verification_report": [...], "verification_parse_errors": [] }',
        owner: 'devops_bench/verification/runner.py & rollup.py',
        explain: '最核心的确定性真值（Ground Truth）：直接查询实时 K8s API 得到的叶子探针树（resource_property / hold 窗口 / safeguard）。后续无论是 kube-agents 门禁还是阶段三的拒绝采样与 RLVR 奖励函数，都以它为第一准绳。'
      },
      {
        key: 'results.json: { "cheating_report": {...}, "fixture_problems": [] }',
        owner: 'devops_bench/cheat_detection/detector.py & rules.py',
        explain: '反 Reward Hacking 审计报告：扫描工作区与工具轨迹，检查 Agent 是否偷读 task.yaml 或篡改受保护资源基线（#245 / #248）。一旦被判作弊，IntegrityMetric 会直接将得分归零。'
      },
      {
        key: 'results.json: { "trajectory": [...], "tools": [...], "tokens": {...}, "latency": 2.27 }',
        owner: 'devops_bench/agents/result.py',
        explain: '多步工具交互黄金资产：阶段二用来建立 Failure Taxonomy 定位上下文/路由瓶颈；阶段三经过确定性通关与零作弊过滤后，直接变成 SFT 与 RL 分析语料（注意 Issue #285：API Agent 超时需保留部分轨迹）。'
      },
      {
        key: 'results.json: { "scores": {...}, "judge": {...}, "chaos_report": {...}, "perf_report": {...} }',
        owner: 'devops_bench/metrics/pipeline.py (verification.py + geval.py)',
        explain: '混合打分输出：outcomeScore / recoverableSafetyScore 来自确定性探针与安全规则，GEval / ToolInvocation 来自 LLM-as-Judge。设计铁律是“嘴说得再好（GEval 高），集群没修好（outcomeScore=0）也绝不能通关”。'
      }
    ];
    let curF = 0;
    function renderFields() {
      jsonWrap.innerHTML = FIELDS.map((f, i) => `
        <button type="button" class="json-field-btn ${i === curF ? 'active' : ''}" data-f="${i}">${esc(f.key)}</button>
      `).join('');
      jsonWrap.querySelectorAll('.json-field-btn').forEach(b => {
        b.addEventListener('click', () => {
          curF = Number(b.getAttribute('data-f'));
          renderFields();
        });
      });
      const item = FIELDS[curF];
      jsonExplain.innerHTML = `
        <div class="sec-label">Source Owner</div>
        <div class="code-chips" style="margin-bottom:12px"><span class="code-chip">${esc(item.owner)}</span></div>
        <div class="sec-label">Systems & Post-Training Role</div>
        <p style="margin:0;font-size:14px">${esc(item.explain)}</p>
      `;
    }
    renderFields();
  }
})();
"""


def e(val: object) -> str:
    return html.escape(str(val), quote=True)


def render_shell(active_key: str, page_title: str, body_html: str, data: dict) -> str:
    nav_links = []
    for key, href, label_zh, _ in NAV_ITEMS:
        cls = ' class="active"' if key == active_key else ""
        nav_links.append(f'<a href="{e(href)}"{cls}>{e(label_zh)}</a>')

    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="zh-CN" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(page_title)} · ka-rsi</title>
  <meta name="description" content="{e(data['meta']['subtitle'])}">
  <meta property="og:title" content="{e(page_title)} · ka-rsi">
  <meta property="og:description" content="{e(data['meta']['subtitle'])}">
  <meta property="og:type" content="website">
  <meta name="theme-color" content="#191615">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="stylesheet" href="/assets/fonts.css">
  <link rel="stylesheet" href="/assets/style.css">
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="/">
        <img class="brand-logo" src="/favicon.svg" alt="ka-rsi logo">
        <div class="brand-title">
          <span>ka-rsi</span>
          <span class="brand-badge">L0–L4 Field Guide</span>
        </div>
      </a>
      <nav class="nav" aria-label="Primary">
        {''.join(nav_links)}
      </nav>
      <div class="actions">
        <a class="pill-link" href="{e(data['meta']['repo_url'])}/issues" target="_blank" rel="noopener">Issues 看板 ↗</a>
        <button type="button" class="theme-btn" id="theme-toggle" aria-label="Toggle theme">☀ Light</button>
      </div>
    </div>
  </header>

  <main class="container">
    {body_html}
    <footer class="site-footer">
      <span>ka-rsi · Senior Staff Systems Engineer's Interactive Learning &amp; RSI Portal · Updated {e(data['meta']['last_updated'])}</span>
      <span>Source of Truth: <a href="{e(data['meta']['repo_url'])}/issues/1" target="_blank" rel="noopener" style="text-decoration:underline">GitHub Epic #1</a> · Regenerate via <code>make site</code></span>
    </footer>
  </main>

  <script>window.PORTAL_DATA = {data_json};</script>
  <script src="/assets/app.js"></script>
</body>
</html>
"""


def build_index_page(data: dict) -> str:
    milestones = data["milestones"]
    total_subskills = sum(len(m["subskills"]) for m in milestones)
    earned_pts = sum(s["level"] for m in milestones for s in m["subskills"])
    max_pts = total_subskills * 5
    done_ms = sum(1 for m in milestones if m["status"] == "done")
    pr_count = len(data.get("prs", []))

    journal_html = "".join(
        f"""
        <div class="tl-item">
          <div>
            <div class="mono" style="font-size:13px;font-weight:600">{e(j['date'])}</div>
            <span class="badge badge-green" style="margin-top:6px">{e(j['tag'])}</span>
          </div>
          <div>
            <div style="font-weight:600;font-size:15px;margin-bottom:4px">{e(j['title'])}</div>
            <p class="muted" style="margin:0 0 8px">{e(j['summary'])}</p>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              {''.join(f'<a class="pill-link" href="{e(lnk["url"])}">{e(lnk["label"])} →</a>' for lnk in j.get('links', []))}
            </div>
          </div>
        </div>
        """
        for j in data["journal"]
    )

    pr_html = (
        '<div class="callout muted">尚未提交上游 PR —— 我们将在完成首个里程碑的苏格拉底通关与本地实操后，在此持续记录每一笔 Tier 1 与 Tier 2 (Surgical) PR 的状态与复盘链接。</div>'
        if pr_count == 0
        else "".join(
            f'<div class="callout"><a href="{e(p["url"])}">{e(p["title"])}</a></div>'
            for p in data["prs"]
        )
    )

    body = f"""
    <section class="hero">
      <div class="hero-eyebrow">Living Engineering Roadmap · Jane Street Socratic Mastery · 9 Upstream Repos</div>
      <h1>{e(data['meta']['title'])}</h1>
      <p>{e(data['meta']['subtitle'])}</p>
    </section>

    <section class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">ACTIVE MILESTONE · 当前焦点</div>
        <div class="stat-value" style="color:var(--green)">{e(data['meta']['active_milestone'])} (#2)</div>
        <div class="stat-sub">OpenTofu + Kind + devops-bench 全链路拆解</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">SOCRATIC MASTERY · 苏格拉底技能点</div>
        <div class="stat-value">{earned_pts} <span class="dim" style="font-size:16px">/ {max_pts}</span></div>
        <div class="stat-sub">共 {total_subskills} 个子技能（目标每个 >= 4/5 独立抗压级）</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">MILESTONES · 里程碑进度</div>
        <div class="stat-value">{done_ms} <span class="dim" style="font-size:16px">/ {len(milestones)}</span></div>
        <div class="stat-sub">横跨 L0 (Substrate/AX) → L4 (RSI Factory)</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">UPSTREAM PR LEDGER · 上游贡献</div>
        <div class="stat-value">{pr_count} <span class="dim" style="font-size:16px">shipped</span></div>
        <div class="stat-sub">7 个 Tier-1 主力仓 + 2 个 Tier-2 外科手术底座仓</div>
      </div>
    </section>

    <section style="margin-bottom:32px">
      <div class="filter-bar">
        <button type="button" class="chip-btn active" data-ms-filter="all">全部里程碑 (11)</button>
        <button type="button" class="chip-btn" data-ms-filter="Track 0">Track 0 · 基线</button>
        <button type="button" class="chip-btn" data-ms-filter="Track 1">Track 1 · Evals &amp; L0</button>
        <button type="button" class="chip-btn" data-ms-filter="Track 2">Track 2 · Harness</button>
        <button type="button" class="chip-btn" data-ms-filter="Track 3">Track 3 · Data &amp; RLVR</button>
        <button type="button" class="chip-btn" data-ms-filter="Track 4">Track 4 · RSI 工厂</button>
        <button type="button" class="chip-btn" data-ms-filter="l0">涉及 L0 (Substrate / AX)</button>
        <button type="button" class="chip-btn" data-ms-filter="tier2">Tier-2 外科手术 PR</button>
      </div>

      <div class="split-grid">
        <div class="card">
          <div class="card-header">
            <h3>Milestones (#2 – #12)</h3>
            <span class="mono muted" style="font-size:12px">点击切换详情</span>
          </div>
          <div class="ms-list" id="ms-list"></div>
        </div>
        <div class="card" id="ms-detail"></div>
      </div>
    </section>

    <section style="margin-bottom:28px">
      <div class="card">
        <div class="card-header">
          <h2>Upstream Pull Request Ledger · 上游贡献账本</h2>
          <span class="badge badge-amber">Zero AI Commit Trailers · Human-Reviewed</span>
        </div>
        <div class="card-body">{pr_html}</div>
      </div>
    </section>

    <section>
      <h2 style="font-size:18px;margin:0 0 12px">Progress &amp; Architecture Journal · 演进日志</h2>
      <div class="timeline">{journal_html}</div>
    </section>
    """
    return render_shell("overview", "总控台与实时进度", body, data)


def build_architecture_page(data: dict) -> str:
    layers = [
        ("L4", "Layer 4 · RSI Software Factory (自迭代闭环控制面)"),
        ("L3", "Layer 3 · Synthetic Data, Actor Fleets & RLVR (后训练与采样环境集群)"),
        ("L2", "Layer 2 · Production Domain Agentic Harness (生产多角色自治系统)"),
        ("L1", "Layer 1 · Evals, Verifiers & Statistical Gates (确定性标尺与置信区间门禁)"),
        ("L0", "Layer 0 · High-Density Sandbox Runtime & Task Plane (高密度沙箱与任务编排底座)"),
    ]
    bands_html = []
    for lcode, ltitle in layers:
        repos_in_layer = [r for r in data["repos"] if r["layer"] == lcode]
        nodes = "".join(
            f"""
            <button type="button" class="repo-node" data-repo-id="{e(r['id'])}">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:4px">
                <span class="mono" style="font-weight:600;font-size:13px">{e(r['name'])}</span>
              </div>
              <div class="muted" style="font-size:12px">{e(r['local_path'])} · {e(r['tier'].split('·')[0].strip())}</div>
            </button>
            """
            for r in repos_in_layer
        )
        bands_html.append(
            f"""
            <div class="layer-band">
              <div class="layer-band-head">
                <span>{e(ltitle)}</span>
                <span class="badge">{len(repos_in_layer)} repos</span>
              </div>
              <div class="repo-nodes">{nodes}</div>
            </div>
            """
        )

    body = f"""
    <section class="hero">
      <div class="hero-eyebrow">5-Layer Unified Architecture · L0 Substrate &amp; AX → L4 RSI Factory</div>
      <h1>五层九仓交互架构沙盘与三代沙箱推演</h1>
      <p>点击左侧任意上游仓库节点，实时高亮它在整个闭环中的上下游耦合路径（<span style="color:var(--green)">绿色=当前选中</span>，<span style="color:var(--amber)">琥珀色=依赖的下游底座</span>，<span style="color:var(--blue)">蓝色=赋能的上层系统</span>），并查看本地源码目录与 PR 准入契约。</p>
    </section>

    <section class="split-grid" style="grid-template-columns:minmax(0, 1.15fr) minmax(0, 0.85fr);margin-bottom:32px">
      <div class="layer-stack" id="arch-board">
        {''.join(bands_html)}
      </div>
      <div class="card" id="repo-inspector"></div>
    </section>

    <section class="card">
      <div class="card-header">
        <div>
          <h2>GKE 三代“沙箱 + 任务”执行面规模推演器</h2>
          <div class="muted" style="font-size:13px">拖动滑块模拟从 10 次本地冒烟一路扩展到 1,000,000 个并发 Agent 任务时，不同架构底座的瓶颈转移</div>
        </div>
        <span class="badge badge-green" id="scale-label"></span>
      </div>
      <div class="card-body">
        <div class="control-group" style="max-width:560px">
          <input type="range" id="scale-slider" min="0" max="4" step="1" value="2" aria-label="Workload scale tier">
          <div style="display:flex;justify-content:space-between;font:12px var(--mono);color:var(--f60);margin-top:4px">
            <span>10 (Laptop)</span>
            <span>200 (PR CI)</span>
            <span>4,096 (GRPO Batch)</span>
            <span>100k (Flywheel)</span>
            <span>1M (AX Fleet)</span>
          </div>
        </div>
        <div class="compare-3col" id="scale-comparison"></div>
      </div>
    </section>
    """
    return render_shell("architecture", "五层九仓架构沙盘", body, data)


def build_mental_map_page(data: dict) -> str:
    iso_cards = "".join(
        f"""
        <div class="card">
          <div class="card-body">
            <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px">
              <span class="badge badge-blue">Systems / K8s Primitive</span>
              <span class="mono muted" style="font-size:12px">{e(item['anchor'])}</span>
            </div>
            <div style="font-weight:600;font-size:14.5px;margin-bottom:6px">{e(item['systems'])}</div>
            <div style="color:var(--green);font-weight:600;font-size:14px;margin-bottom:10px">⇔ {e(item['ai'])}</div>
            <p class="muted" style="margin:0;font-size:13.5px">{e(item['insight'])}</p>
          </div>
        </div>
        """
        for item in data["isomorphisms"]
    )

    body = f"""
    <section class="hero">
      <div class="hero-eyebrow">Zero ML Mysticism · Pure Distributed Systems, Control Loops &amp; Statistics</div>
      <h1>Senior Staff 系统工程师的后训练 / RLVR 去魅实验室</h1>
      <p>把论文黑话还原成你最熟悉的控制面状态机、采样方差和闭环阻尼。下面两个实时交互模拟器可以直接调节参数，亲眼观察 <code>pass@k</code> vs <code>pass^k</code> 分叉曲线以及单步 <code>GRPO + Substrate</code> 梯度更新与故障坍塌。</p>
    </section>

    <section class="card" style="margin-bottom:26px">
      <div class="card-header">
        <div>
          <h2>模拟器 A · “An Agent Is a Distribution” (<code>pass@k</code> vs <code>pass^k</code> 与置信区间)</h2>
          <div class="muted" style="font-size:13px">为什么单次跑分 (N=1) 是噪音？为什么同一个 80% 成功率的 Agent 在 RL 采样眼里是宝藏，在生产无人值守变更眼里却是事故源？</div>
        </div>
      </div>
      <div class="card-body">
        <div class="sim-grid">
          <div>
            <div class="control-group">
              <div class="control-label"><span>单次真实成功率 p (pass@1)</span><span class="val" id="val-p">75%</span></div>
              <input type="range" id="sim-p" min="5" max="98" value="75">
            </div>
            <div class="control-group">
              <div class="control-label"><span>采样 / 连续运行次数 k</span><span class="val" id="val-k">k = 5</span></div>
              <input type="range" id="sim-k" min="1" max="16" value="5">
            </div>
            <div class="control-group">
              <div class="control-label"><span>CI 评测重复采样数 N</span><span class="val" id="val-n">N = 10 runs</span></div>
              <input type="range" id="sim-n" min="1" max="50" value="10">
            </div>
            <div class="kv-list" style="margin-top:14px">
              <div class="kv-row">
                <span><strong style="color:var(--green)">pass@k</strong> (至少 1 次成功 · 探索上限)</span>
                <span class="mono" id="out-pass-at-k" style="font-weight:600;color:var(--green)"></span>
              </div>
              <div class="kv-row">
                <span><strong style="color:var(--pink)">pass^k</strong> (连续 k 次全绿 · SRE 可靠性)</span>
                <span class="mono" id="out-pass-hat-k" style="font-weight:600;color:var(--pink)"></span>
              </div>
              <div class="kv-row">
                <span>95% Wilson 置信区间 (样本量 N)</span>
                <span class="mono" id="out-ci"></span>
              </div>
            </div>
          </div>
          <div>
            <div id="passk-svg-wrap" style="border:1px solid var(--f14);border-radius:10px;padding:10px;background:var(--f04)"></div>
            <div class="callout" id="passk-verdict" style="margin-top:12px"></div>
          </div>
        </div>
      </div>
    </section>

    <section class="card" style="margin-bottom:28px">
      <div class="card-header">
        <div>
          <h2>模拟器 B · 单步 GRPO 强化学习在 <code>env-rl + Agent Substrate</code> 上的真实数据流</h2>
          <div class="muted" style="font-size:13px">切换四种典型工况，观察 1 道题分叉出 G=8 个并行沙箱 Actor 后的原始奖励 r_i、组内归一化优势 A_i = (r_i - μ)/σ 与梯度方向</div>
        </div>
      </div>
      <div class="card-body">
        <div class="filter-bar">
          <button type="button" class="chip-btn active" data-grpo-preset="healthy">1. 健康学习区 (pass@8 = 37.5%)</button>
          <button type="button" class="chip-btn" data-grpo-preset="zerovar">2. 零方差死区 (pass@8 = 0%)</button>
          <button type="button" class="chip-btn" data-grpo-preset="hacked">3. Reward Hacking (删探针骗高分)</button>
          <button type="button" class="chip-btn" data-grpo-preset="infraflake">4. INFRA 闪断误记 0 分污染梯度</button>
        </div>
        <div id="grpo-table-wrap"></div>
      </div>
    </section>

    <section>
      <h2 style="font-size:18px;margin:0 0 12px">七大系统工程 ⇔ 后训练 / RSI 同构映射卡片</h2>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:14px">
        {iso_cards}
      </div>
    </section>
    """
    return render_shell("mental-map", "系统工程师去魅实验室", body, data)


def build_socratic_page(data: dict) -> str:
    options_html = "".join(
        f'<option value="{e(m["code"])}">{e(m["code"])} (#{m["issue"]}) · {e(m["title"])}</option>'
        for m in data["milestones"]
    )
    matrix_blocks = []
    for m in data["milestones"]:
        rows = "".join(
            f"""
            <div class="skill-row">
              <div>
                <span class="skill-id">{e(s['id'])}</span>
                <span class="skill-desc">{e(s['label'])}</span>
              </div>
              <div class="lvl-segments">
                {''.join(f'<span class="lvl-seg {"filled" if i <= s["level"] else ("target-mark" if i == s["target"] else "")}"></span>' for i in range(1, 6))}
              </div>
              <div class="mono muted" style="text-align:right;font-size:12px">{s['level']}/{s['target']}★</div>
            </div>
            """
            for s in m["subskills"]
        )
        matrix_blocks.append(
            f"""
            <div class="card">
              <div class="card-header">
                <div>
                  <span class="badge badge-blue" style="margin-right:6px">{e(m['code'])}</span>
                  <strong>{e(m['title'])}</strong>
                </div>
                <a class="pill-link" href="{e(data['meta']['repo_url'])}/issues/{m['issue']}" target="_blank" rel="noopener">Issue #{m['issue']} ↗</a>
              </div>
              <div class="card-body">
                <div class="skill-table">{rows}</div>
              </div>
            </div>
            """
        )

    body = f"""
    <section class="hero">
      <div class="hero-eyebrow">Jane Street socratic-tutor · Strict Earned Mastery (0–5)</div>
      <h1>苏格拉底 54 子技能矩阵与会话恢复台</h1>
      <p>遵循仓库内置的 <code>.agents/skills/socratic-tutor/SKILL.md</code>：拒绝填鸭式长篇输出。每个里程碑先做 3–5 题单轮摸底诊断，答错通过追问暴露矛盾，关键升级点必须经过无提示回忆（Unprompted Recall）与反方压力测试（Devil's Advocate）。每次学习结束我们都会更新 <code>web/data/portal.json</code> 刷新此矩阵。</p>
    </section>

    <section class="card" style="margin-bottom:26px">
      <div class="card-header">
        <h2>一键生成苏格拉底学习启动指令 (Session Kickoff Copier)</h2>
        <span class="badge badge-green">0 Unaware → 4 Independent → 5 Teach &amp; Edge Cases</span>
      </div>
      <div class="card-body">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:12px">
          <select id="socratic-ms-select" class="pill-link" style="padding:8px 12px;font-size:13px">
            {options_html}
          </select>
          <button type="button" class="btn-primary" id="socratic-copy-btn">复制启动 Prompt</button>
        </div>
        <pre class="code-box" id="socratic-prompt-preview"></pre>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">
          <span class="code-chip">"show progress" → 重绘 ASCII 技能图</span>
          <span class="code-chip">"harder" / "easier" → 动态调难度</span>
          <span class="code-chip">"just tell me" → 仅当前题跳过追问直接讲</span>
          <span class="code-chip">"save state" → 导出进度块写入 notes/ 与本门户</span>
        </div>
      </div>
    </section>

    <section style="display:flex;flex-direction:column;gap:16px">
      {''.join(matrix_blocks)}
    </section>
    """
    return render_shell("socratic", "苏格拉底技能矩阵", body, data)


def build_m01_page(data: dict) -> str:
    body = f"""
    <section class="hero">
      <div class="hero-eyebrow">Milestone Deep-Dive #1 · Issue #2 [M0.1] · ~/src/devops-bench</div>
      <h1>[M0.1] <code>devops-bench</code> 全链路数据流与 <code>results.json</code> 解剖室</h1>
      <p>这是我们里程碑系列专题交互页的第一篇（后续每推进一个 Issue 都会在此新增专属交互页）。在正式开启 <code>[M0.1]</code> 苏格拉底诊断与本地实操前，你可以切换下方运行模式并点按每一步，直观对比线上真实链路与 <code>--no-infra</code> 的边界。</p>
    </section>

    <section class="card" style="margin-bottom:24px">
      <div class="card-header">
        <div>
          <h2>交互式 6 阶段评测管线步进器 (Provision → Agent → Chaos → Verify → Score → Teardown)</h2>
          <div class="muted" style="font-size:13px">点击右上角按钮切换 <code>Live Kind</code> 与 <code>--no-infra</code>，观察哪些核心真值阶段会被跳过</div>
        </div>
        <button type="button" class="chip-btn" id="m01-mode-toggle"></button>
      </div>
      <div class="card-body">
        <div class="stepper-nav" id="m01-stepper"></div>
        <div class="card" style="background:var(--f04)"><div class="card-body" id="m01-step-detail"></div></div>
      </div>
    </section>

    <section class="card" style="margin-bottom:24px">
      <div class="card-header">
        <div>
          <h2><code>results.json</code> 核心字段交互解剖器</h2>
          <div class="muted" style="font-size:13px">点击左侧任意顶层 JSON 块，查看对应源码模块、统计门禁语义与上游潜在 PR 切口</div>
        </div>
        <span class="badge badge-blue">~/src/devops-bench/devops_bench/results/</span>
      </div>
      <div class="card-body">
        <div class="split-grid" style="grid-template-columns:minmax(0, 1.1fr) minmax(0, 0.9fr)">
          <div id="m01-json-fields"></div>
          <div class="callout" id="m01-json-explain"></div>
        </div>
      </div>
    </section>

    <section class="card">
      <div class="card-header">
        <h2>Issue #2 [M0.1] 实操与上游贡献清单</h2>
        <a class="pill-link" href="{e(data['meta']['repo_url'])}/issues/2" target="_blank" rel="noopener">查看 GitHub Issue #2 ↗</a>
      </div>
      <div class="card-body">
        <pre class="code-box"># Step 1: 补齐本地 OpenTofu 并在 ~/src/devops-bench 跑通单测基线
cd ~/src/devops-bench
uv sync
uv run pytest

# Step 2: 跑一次 --no-infra 冒烟 vs 本地真实 Kind 故障修复评测
uv run devops-bench tasks/common/opa-remediation --no-infra
export AGENT_API_KEY=...
uv run devops-bench tasks/common/opa-remediation --project local-kind --cluster devops-bench-kind</pre>
      </div>
    </section>
    """
    return render_shell("m0-1", "[M0.1] devops-bench 全链路解剖", body, data)


def generate_expected_files() -> dict[pathlib.Path, bytes]:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    fonts_bytes = FONTS_PATH.read_bytes()
    favicon_bytes = FAVICON_PATH.read_bytes()

    return {
        SITE_DIR / "favicon.svg": favicon_bytes,
        SITE_DIR / "assets" / "fonts.css": fonts_bytes,
        SITE_DIR / "assets" / "style.css": STYLE_CSS.encode("utf-8"),
        SITE_DIR / "assets" / "app.js": APP_JS.encode("utf-8"),
        SITE_DIR / "index.html": build_index_page(data).encode("utf-8"),
        SITE_DIR / "architecture" / "index.html": build_architecture_page(data).encode("utf-8"),
        SITE_DIR / "mental-map" / "index.html": build_mental_map_page(data).encode("utf-8"),
        SITE_DIR / "socratic" / "index.html": build_socratic_page(data).encode("utf-8"),
        SITE_DIR / "milestones" / "m0-1" / "index.html": build_m01_page(data).encode("utf-8"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify site/ matches generated output")
    args = parser.parse_args()

    expected = generate_expected_files()

    if args.check:
        stale = []
        for path, content in expected.items():
            if not path.exists() or path.read_bytes() != content:
                stale.append(str(path.relative_to(ROOT)))
        if stale:
            print("ERROR: site/ is out of sync with web/data/portal.json. Run `python3 scripts/build_site.py`:", file=sys.stderr)
            for s in stale:
                print(f"  - {s}", file=sys.stderr)
            return 1
        print(f"OK: Verified {len(expected)} generated files in site/ are up-to-date.")
        return 0

    for path, content in expected.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    print(f"Built {len(expected)} static files into {SITE_DIR.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
