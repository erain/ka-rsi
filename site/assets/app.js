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
        `Use socratic-tutor — 开始推进 Issue #${m.issue} [${m.code}] (${m.title})。\n` +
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
