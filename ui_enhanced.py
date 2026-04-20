#!/usr/bin/env python
"""
MeshClean Debugger Environment - Hackathon-Ready UI
Professional pipeline debugging visualization with AI agent reasoning
Features:
- 2-column responsive layout
- Step-by-step pipeline visualization
- Real-time agent thinking panel
- Interactive DAG with node animations
- Final result dashboard
"""

from flask import Flask, jsonify, request
import traceback
import json
import time

app = Flask(__name__, static_folder=None)

# Store session data
SESSIONS = {}

HTML = """<!DOCTYPE html>
<html><head>
<title>MeshClean Debugger - Enhanced</title>
<meta charset="utf-8">
<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
  background: #0f0f0f;
  color: #d0d0d0;
  line-height: 1.6;
  overflow-x: hidden;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.container {
  max-width: 1600px;
  margin: 0 auto;
  padding: 24px;
}

header {
  margin-bottom: 24px;
}

h1 {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 4px;
  letter-spacing: -0.8px;
  color: #f0f0f0;
}

p {
  color: #999;
  font-size: 13px;
  font-weight: 400;
}

.error-summary {
  background: linear-gradient(135deg, #1f0f0f 0%, #2a1515 100%);
  border: 1px solid #dd2222;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 24px;
  display: none;
}

.error-summary.show {
  display: block;
}

.error-summary h3 {
  color: #ff6b6b;
  font-size: 14px;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 700;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
}

.error-badges {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.badge {
  background: #1a1a1a;
  border: 1px solid #2a2a2a;
  padding: 8px 12px;
  border-radius: 4px;
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.badge.error { color: #ff6b6b; border-color: #dd2222; }
.badge.affected { color: #ffb84d; border-color: #ff8800; }
.badge.count { color: #888; }

.layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.left-column {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.right-column {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.panel {
  background: #1a1a1a;
  border: 1px solid #2a2a2a;
  border-radius: 8px;
  padding: 18px;
}

.panel h2 {
  font-size: 13px;
  text-transform: uppercase;
  color: #4a9eff;
  margin-bottom: 14px;
  letter-spacing: 1px;
  font-weight: 700;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
}

select, textarea, button {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
  font-size: 12px;
  font-weight: 500;
}

select, textarea {
  background: #0f0f0f;
  border: 1px solid #2a2a2a;
  color: #d0d0d0;
  padding: 10px;
  border-radius: 4px;
  width: 100%;
}

textarea {
  resize: vertical;
  line-height: 1.6;
  letter-spacing: 0.3px;
}

select {
  height: 36px;
}

button {
  background: #4a9eff;
  color: white;
  padding: 10px 18px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
  font-size: 13px;
  transition: background 0.2s;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
}

button:hover {
  background: #357abd;
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

button.secondary {
  background: #2a5a3a;
  color: #88d498;
}

button.secondary:hover {
  background: #1f4a2a;
}

.button-group {
  display: flex;
  gap: 12px;
  margin-top: 12px;
}

.progress-container {
  margin-top: 12px;
}

.progress-bar {
  width: 100%;
  height: 4px;
  background: #2a2a2a;
  border-radius: 2px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #4a9eff;
  width: 0%;
  transition: width 0.3s ease;
  border-radius: 2px;
}

.progress-text {
  font-size: 11px;
  color: #888;
  margin-top: 4px;
}

.error {
  display: none;
  color: #ff6b6b;
  font-size: 13px;
  margin-top: 12px;
  padding: 10px;
  background: #1f1010;
  border-left: 3px solid #ff6b6b;
  border-radius: 2px;
}

.loading {
  display: none;
  color: #888;
  font-size: 13px;
  margin-top: 10px;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

#graphContainer {
  width: 100%;
  height: 450px;
  position: relative;
  background: #0a0a0a;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  overflow: hidden;
  padding: 16px;
  border: 1px solid #2a2a2a;
}

#svgContainer {
  width: 100%;
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

svg {
  width: 100%;
  height: 100%;
  display: block;
  max-width: 100%;
}

.node-circle {
  stroke-width: 3;
  transition: all 0.3s ease;
  cursor: pointer;
  filter: drop-shadow(0 2px 8px rgba(0,0,0,0.5));
}

.node-circle:hover {
  filter: drop-shadow(0 4px 16px rgba(0,0,0,0.8));
  r: scale(1.15);
}

.node-circle.healthy { fill: #22dd22; stroke: #88ff88; }
.node-circle.failed { fill: #ff3333; stroke: #ff6666; }
.node-circle.affected { fill: #ffaa22; stroke: #ffdd88; }
.node-circle.analyzing { fill: #22aaff; stroke: #88ddff; animation: pulse-glow 1.5s infinite; }

@keyframes pulse-glow {
  0%, 100% { filter: drop-shadow(0 2px 8px rgba(0,0,0,0.5)) drop-shadow(0 0 8px rgba(34,170,255,0.4)); }
  50% { filter: drop-shadow(0 2px 8px rgba(0,0,0,0.5)) drop-shadow(0 0 16px rgba(34,170,255,0.8)); }
}

.node-label {
  font-size: 14px;
  text-anchor: middle;
  dominant-baseline: middle;
  fill: #000;
  font-weight: 800;
  pointer-events: none;
  letter-spacing: 0px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
}

.node-sublabel {
  font-size: 10px;
  text-anchor: middle;
  fill: #333;
  pointer-events: none;
}

.graph-header {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #2a2a2a;
}

.graph-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.graph-title-label {
  background: #4a9eff;
  color: white;
  padding: 6px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.graph-controls {
  display: flex;
  gap: 8px;
}

.graph-btn {
  background: transparent;
  border: 1px solid #2a2a2a;
  color: #888;
  width: 32px;
  height: 32px;
  padding: 0;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  transition: all 0.2s;
}

.graph-btn:hover {
  background: #1a1a1a;
  border-color: #4a9eff;
  color: #4a9eff;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  color: #aaa;
}

.graph-legend {
  width: 100%;
  display: flex;
  justify-content: center;
  gap: 24px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #2a2a2a;
  flex-wrap: wrap;
}

.edge-path {
  stroke: #4a9eff;
  stroke-width: 2.5;
  fill: none;
  opacity: 0.7;
  marker-end: url(#arrowhead);
  transition: stroke-opacity 0.3s ease;
}

.edge-path.highlighted {
  opacity: 1;
  stroke: #7a9eff;
  stroke-width: 3;
}

#arrowhead {
  fill: #4a9eff;
}

.agent-panel {
  background: #0a2a4a;
  border: 1px solid #2a5a7a;
  border-radius: 6px;
  padding: 14px;
  min-height: 200px;
  font-family: 'Monaco', monospace;
  font-size: 12px;
}

.agent-message {
  margin: 10px 0;
  padding: 8px;
  background: #0f0f0f;
  border-left: 3px solid #4a9eff;
  border-radius: 2px;
  line-height: 1.5;
  color: #d0d0d0;
  font-size: 12px;
  font-weight: 500;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
}

.agent-message.thought {
  border-left-color: #7a9eff;
  color: #a0d0ff;
}

.agent-message.action {
  border-left-color: #4a9e4a;
  color: #88d498;
}

.agent-message.result {
  border-left-color: #ffb84d;
  color: #ffd699;
}

.steps-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 350px;
  overflow-y: auto;
}

.step-item {
  padding: 10px;
  background: #0f0f0f;
  border-left: 3px solid #2a2a2a;
  border-radius: 2px;
  font-size: 12px;
  display: flex;
  gap: 12px;
  font-weight: 500;
}

.step-item.active {
  background: #1a2a3a;
  border-left-color: #4a9eff;
  box-shadow: 0 0 8px rgba(74, 158, 255, 0.2);
  font-weight: 600;
}

.step-number {
  color: #4a9eff;
  font-weight: 700;
  min-width: 35px;
  flex-shrink: 0;
}

.step-content {
  flex: 1;
}

.step-action {
  color: #e0e0e0;
  font-weight: 500;
}

.step-reward {
  color: #88d498;
  font-weight: 600;
  font-size: 11px;
}

.node-details-panel {
  background: #0a2a4a;
  border: 1px solid #2a5a7a;
  border-radius: 6px;
  padding: 14px;
  display: none;
  font-family: 'Monaco', monospace;
  font-size: 11px;
}

.node-details-panel.show {
  display: block;
}

.detail-row {
  margin: 8px 0;
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 12px;
}

.detail-label {
  color: #4a9eff;
  font-weight: 600;
}

.detail-value {
  color: #d0d0d0;
  word-break: break-all;
}

.before-after {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-top: 12px;
}

.before-after .panel {
  padding: 12px;
  min-height: 120px;
}

.before-after h3 {
  font-size: 11px;
  color: #4a9eff;
  margin-bottom: 8px;
}

.status-ok {
  color: #4a9e4a;
}

.status-error {
  color: #9e4a4a;
}

.tooltip {
  position: relative;
  border-bottom: 1px dotted #4a9eff;
  cursor: help;
}

.tooltip:hover::after {
  content: attr(data-tooltip);
  position: absolute;
  bottom: 120%;
  left: 0;
  background: #2a2a2a;
  color: #d0d0d0;
  padding: 8px;
  border-radius: 4px;
  font-size: 11px;
  white-space: nowrap;
  border: 1px solid #4a9eff;
  z-index: 1000;
  font-family: sans-serif;
}

@media (max-width: 1200px) {
  .layout {
    grid-template-columns: 1fr;
  }
  .before-after {
    grid-template-columns: 1fr;
  }
}

.empty-state {
  color: #666;
  text-align: center;
  padding: 24px;
  font-size: 12px;
}
</style>
</head><body>
<div class="container">
<header>
  <h1>MeshClean Debugger</h1>
  <p>AI-powered root cause analysis for data pipelines</p>
</header>

<div class="error-summary" id="errorSummary">
  <h3>Pipeline Failure Detected</h3>
  <div class="error-badges">
    <div class="badge error"><span>[!]</span> Root Cause: <strong id="rootCauseNode">N/A</strong></div>
    <div class="badge affected"><span>[*]</span> Affected Nodes: <strong id="affectedCount">0</strong></div>
    <div class="badge count"><span>[#]</span> Total Issues: <strong id="totalErrors">0</strong></div>
  </div>
</div>

<div class="layout">
<div class="left-column">
  <div class="panel">
    <h2>Configuration</h2>
    <select id="taskSelect" onchange="updateTask()">
      <option value="task_1">Task 1: Easy - Simple Linear</option>
      <option value="task_2">Task 2: Medium - ETL Pipeline</option>
      <option value="task_3">Task 3: Hard - Complex DAG</option>
    </select>
    <div style="margin-top: 12px;">
      <textarea id="taskInfo" readonly style="min-height: 80px;"></textarea>
    </div>
  </div>

  <div class="panel">
    <h2>Pipeline Graph</h2>
    <div class="graph-header">
      <div class="graph-title">
        <div class="graph-title-label">Pipeline Structure</div>
      </div>
      <div class="graph-controls">
        <button class="graph-btn" title="Fullscreen" onclick="fullscreenGraph()">&#x26F6;</button>
        <button class="graph-btn" title="Download Graph" onclick="downloadGraph()">&#x2B73;</button>
        <button class="graph-btn" title="Share" onclick="shareGraph()">&#x1F4A4;</button>
      </div>
    </div>
    <p style="color: #888; font-size: 12px; margin-bottom: 12px;">Interactive dependency graph with traversal visualization</p>
    <div id="graphContainer"></div>
    <div id="nodeDetailsPanel" class="node-details-panel">
      <h3 style="font-weight: 700; font-size: 13px;">Node Details</h3>
      <div id="nodeDetails"></div>
    </div>
  </div>

  <div class="panel">
    <h2>Agent Thinking</h2>
    <div id="agentPanel" class="agent-panel">
      <div class="empty-state">Waiting to run...</div>
    </div>
  </div>
</div>

<div class="right-column">
  <div class="panel">
    <h2>Controls</h2>
    <button id="runBtn" onclick="runDebugger()">Run Debugger</button>
    <button id="replayBtn" onclick="replaySteps()" class="secondary" style="display:none;">Replay</button>
    <div id="loading" class="loading">Thinking...</div>
    <div id="error" class="error"></div>
    <div class="progress-container" id="progressContainer" style="display:none">
      <div class="progress-bar">
        <div class="progress-fill" id="progressFill"></div>
      </div>
      <div class="progress-text">
        <span id="progressText">0%</span> Complete - 
        <span id="stepCounter">0 steps</span>
      </div>
    </div>
  </div>

  <div class="panel">
    <h2>Execution Steps</h2>
    <div id="stepsList" class="steps-list">
      <div class="empty-state">No steps yet</div>
    </div>
  </div>

  <div class="panel">
    <h2>Error Log</h2>
    <textarea id="errorLog" readonly style="min-height: 100px;"></textarea>
  </div>

  <div class="before-after">
    <div class="panel">
      <h3>Analysis</h3>
      <textarea id="analysis" readonly style="min-height: 100px;"></textarea>
    </div>
    <div class="panel">
      <h3>Summary</h3>
      <textarea id="summary" readonly style="min-height: 100px;"></textarea>
    </div>
  </div>
</div>
</div>
</div>

<script>
let currentSession = null;
let stepAnimationIndex = 0;
let allSteps = [];
let graphData = null;

const API = {
  task: url => fetch(url).then(r => r.json()),
  run: url => fetch(url).then(r => r.json()),
  step: (url, index) => fetch(url + '?step=' + index).then(r => r.json())
};

function showErr(msg) {
  const el = document.getElementById('error');
  el.textContent = 'Error: ' + msg;
  el.style.display = 'block';
}

function clearErr() {
  document.getElementById('error').style.display = 'none';
}

function updateAgentPanel(message, type = 'thought') {
  const panel = document.getElementById('agentPanel');
  const msg = document.createElement('div');
  msg.className = 'agent-message ' + type;
  msg.textContent = message;
  panel.appendChild(msg);
  panel.scrollTop = panel.scrollHeight;
}

function getNodeStatus(nodeName, failedNodes, affectedNodes) {
  if (failedNodes && failedNodes.includes(nodeName)) return 'failed';
  if (affectedNodes && affectedNodes.includes(nodeName)) return 'affected';
  return 'healthy';
}

function drawGraph(config_nodes, failedNodes = [], affectedNodes = [], analyzingNode = null) {
  const container = document.getElementById('graphContainer');
  
  // Build dynamic config from actual nodes
  const config = {
    width: 600,
    height: Math.max(280, config_nodes.length * 80 + 80),
    nodes: config_nodes,
    edges: [] // Will be built if needed
  };
  
  graphData = config;
  
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', `0 0 ${config.width} ${config.height}`);
  svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
  
  const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
  const marker = document.createElementNS('http://www.w3.org/2000/svg', 'marker');
  marker.setAttribute('id', 'arrowhead');
  marker.setAttribute('markerWidth', '10');
  marker.setAttribute('markerHeight', '10');
  marker.setAttribute('refX', '9');
  marker.setAttribute('refY', '3');
  marker.setAttribute('orient', 'auto');
  const polygon = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
  polygon.setAttribute('points', '0 0, 10 3, 0 6');
  polygon.setAttribute('fill', '#666');
  marker.appendChild(polygon);
  defs.appendChild(marker);
  svg.appendChild(defs);
  
  const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
  bg.setAttribute('width', config.width);
  bg.setAttribute('height', config.height);
  bg.setAttribute('fill', '#0a0a0a');
  svg.appendChild(bg);
  
  // Draw nodes
  config.nodes.forEach(node => {
    const status = getNodeStatus(node.id, failedNodes, affectedNodes);
    const isAnalyzing = node.id === analyzingNode;
    
    const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    circle.setAttribute('cx', node.x);
    circle.setAttribute('cy', node.y);
    circle.setAttribute('r', node.r);
    circle.setAttribute('class', 'node-circle ' + (isAnalyzing ? 'analyzing' : status));
    circle.setAttribute('data-node', node.id);
    circle.onclick = () => showNodeDetails(node.id);
    svg.appendChild(circle);
    
    const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    label.setAttribute('x', node.x);
    label.setAttribute('y', node.y);
    label.setAttribute('class', 'node-label');
    label.textContent = node.label;
    svg.appendChild(label);
  });
  
  container.innerHTML = '';
  
  const svgContainer = document.createElement('div');
  svgContainer.id = 'svgContainer';
  svgContainer.appendChild(svg);
  container.appendChild(svgContainer);
  
  // Add legend
  const legend = document.createElement('div');
  legend.className = 'graph-legend';
  legend.innerHTML = `
    <div class="legend-item">
      <div class="legend-dot" style="background:#22dd22; border-color:#88ff88;"></div>
      <span>Healthy</span>
    </div>
    <div class="legend-item">
      <div class="legend-dot" style="background:#ff3333; border-color:#ff6666;"></div>
      <span>Root Cause</span>
    </div>
    <div class="legend-item">
      <div class="legend-dot" style="background:#ffaa22; border-color:#ffdd88;"></div>
      <span>Affected Node</span>
    </div>
    <div class="legend-item">
      <div class="legend-dot" style="background:#22aaff; border-color:#88ddff;"></div>
      <span>Analyzing</span>
    </div>
  `;
  container.appendChild(legend);
}

function showNodeDetails(nodeId) {
  const node = graphData.nodes.find(n => n.id === nodeId);
  if (!node) return;
  
  const panel = document.getElementById('nodeDetailsPanel');
  const details = document.getElementById('nodeDetails');
  
  const html = `
    <div class="detail-row">
      <div class="detail-label">Node ID:</div>
      <div class="detail-value">${node.id}</div>
    </div>
    <div class="detail-row">
      <div class="detail-label">Name:</div>
      <div class="detail-value">Node ${node.label}</div>
    </div>
    <div class="detail-row">
      <div class="detail-label">Status:</div>
      <div class="detail-value">[info] Run debugger to see details</div>
    </div>
  `;
  
  details.innerHTML = html;
  panel.classList.add('show');
}

function updateTask() {
  const id = document.getElementById('taskSelect').value;
  clearErr();
  
  API.task(`/task/${id}`).then(data => {
    if (data.error) {
      showErr(data.error);
    } else {
      document.getElementById('errorLog').value = data.error_log || 'No error detected';
      document.getElementById('taskInfo').value = `Task: ${data.name}\\nDifficulty: ${data.difficulty.toUpperCase()}\\nNodes: ${data.num_nodes || 3}`;
      
      // Draw graph with dynamic nodes and colors based on task state
      const failedNodes = data.root_cause ? [data.root_cause] : [];
      const affectedNodes = data.affected_nodes || (data.start_node ? [data.start_node] : []);
      
      console.log('Task:', data.name);
      console.log('Root cause:', data.root_cause);
      console.log('Start node:', data.start_node);
      console.log('Nodes config:', data.node_configs);
      
      drawGraph(data.node_configs || [], failedNodes, affectedNodes);
      
      const summary = document.getElementById('errorSummary');
      summary.classList.remove('show');
    }
  }).catch(err => showErr('Task load failed: ' + err.message));
}

function runDebugger() {
  const id = document.getElementById('taskSelect').value;
  const btn = document.getElementById('runBtn');
  clearErr();
  btn.disabled = true;
  document.getElementById('loading').style.display = 'block';
  document.getElementById('progressContainer').style.display = 'block';
  document.getElementById('replayBtn').style.display = 'none';
  document.getElementById('stepsList').innerHTML = '';
  document.getElementById('agentPanel').innerHTML = '';
  
  updateAgentPanel('[*] Starting analysis...', 'thought');
  
  API.run(`/run/${id}`).then(data => {
    if (data.error) {
      showErr(data.error);
    } else {
      currentSession = data;
      allSteps = data.steps || [];
      
      document.getElementById('analysis').value = data.analysis || '';
      document.getElementById('summary').value = data.summary || '';
      
      const summary = document.getElementById('errorSummary');
      document.getElementById('rootCauseNode').textContent = data.root_cause || 'N/A';
      document.getElementById('affectedCount').textContent = (data.affected_nodes || []).length;
      document.getElementById('totalErrors').textContent = data.total_errors || 1;
      summary.classList.add('show');
      
      // Use node_configs from response
      drawGraph(data.node_configs || [], data.failed_nodes || [], data.affected_nodes || []);
      
      if (allSteps.length > 0) {
        stepAnimationIndex = 0;
        animateNextStep();
      } else {
        updateAgentPanel('[OK] Analysis complete!', 'action');
        document.getElementById('progressFill').style.width = '100%';
        document.getElementById('progressText').textContent = '100%';
      }
      
      document.getElementById('replayBtn').style.display = 'inline-block';
    }
  }).catch(err => showErr('Execution failed: ' + err.message))
    .finally(() => {
      btn.disabled = false;
      document.getElementById('loading').style.display = 'none';
    });
}

function animateNextStep() {
  if (stepAnimationIndex >= allSteps.length) {
    document.getElementById('progressFill').style.width = '100%';
    document.getElementById('progressText').textContent = '100%';
    document.getElementById('stepCounter').textContent = allSteps.length + ' steps';
    updateAgentPanel('[OK] Analysis complete!', 'action');
    return;
  }
  
  const step = allSteps[stepAnimationIndex];
  const stepsList = document.getElementById('stepsList');
  
  const item = document.createElement('div');
  item.className = 'step-item active';
  item.innerHTML = `
    <div class="step-number">#${stepAnimationIndex + 1}</div>
    <div class="step-content">
      <div class="step-action">${step.action || step}</div>
      <div class="step-reward">${step.reward ? '→ Reward: ' + step.reward : ''}</div>
    </div>
  `;
  stepsList.appendChild(item);
  
  updateAgentPanel('→ ' + (step.action || step), 'action');
  
  const progress = ((stepAnimationIndex + 1) / allSteps.length) * 100;
  document.getElementById('progressFill').style.width = progress + '%';
  document.getElementById('progressText').textContent = Math.round(progress) + '%';
  document.getElementById('stepCounter').textContent = (stepAnimationIndex + 1) + ' steps';
  
  stepAnimationIndex++;
  setTimeout(animateNextStep, 800);
}

function replaySteps() {
  stepAnimationIndex = 0;
  document.getElementById('stepsList').innerHTML = '';
  document.getElementById('agentPanel').innerHTML = '';
  updateAgentPanel('[*] Replaying analysis...', 'thought');
  animateNextStep();
}

function fullscreenGraph() {
  const container = document.getElementById('graphContainer');
  if (!document.fullscreenElement) {
    if (container.requestFullscreen) {
      container.requestFullscreen();
    } else if (container.webkitRequestFullscreen) {
      container.webkitRequestFullscreen();
    }
  } else {
    if (document.exitFullscreen) {
      document.exitFullscreen();
    }
  }
}

function downloadGraph() {
  const svg = document.querySelector('svg');
  if (!svg) {
    alert('Graph not available');
    return;
  }
  
  const svgData = new XMLSerializer().serializeToString(svg);
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  const img = new Image();
  
  img.onload = function() {
    canvas.width = img.width;
    canvas.height = img.height;
    ctx.fillStyle = '#0a0a0a';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0);
    
    const link = document.createElement('a');
    link.href = canvas.toDataURL('image/png');
    link.download = 'pipeline-graph.png';
    link.click();
  };
  
  img.src = 'data:image/svg+xml;base64,' + btoa(svgData);
}

function shareGraph() {
  const svg = document.querySelector('svg');
  if (!svg) {
    alert('Graph not available');
    return;
  }
  
  const text = 'Check out this MeshClean Pipeline Dependency Graph visualization!';
  
  if (navigator.share) {
    navigator.share({
      title: 'MeshClean Pipeline Graph',
      text: text,
      url: window.location.href
    }).catch(err => console.log('Share failed:', err));
  } else {
    const url = window.location.href;
    const shareText = text + ' ' + url;
    alert('Share link copied to clipboard!\\n' + url);
    navigator.clipboard.writeText(shareText);
  }
}

window.onload = updateTask;
</script>
</body></html>
"""

@app.route('/')
def index():
    return HTML, 200, {'Content-Type': 'text/html; charset=utf-8'}

@app.route('/task/<task_id>')
def get_task(task_id):
    try:
        from pipeline_debug_env import PipelineDebugEnv
        env = PipelineDebugEnv(task_id)
        env.reset()
        
        # Get node states
        root_cause = env.state.current_task.correct_root_cause
        start_node = env.state.current_task.start_node
        nodes = list(env.state.current_task.nodes.keys())
        
        # Build node configuration with positions
        node_configs = []
        num_nodes = len(nodes)
        
        if num_nodes <= 3:
            # Linear layout
            positions = [(80 + i*130, 140) for i in range(num_nodes)]
        elif num_nodes <= 4:
            # Linear layout
            positions = [(60 + i*130, 140) for i in range(num_nodes)]
        else:
            # DAG layout - two columns
            left_nodes = (num_nodes + 1) // 2
            positions = []
            for i in range(left_nodes):
                positions.append((80, 100 + i*100))
            for i in range(num_nodes - left_nodes):
                positions.append((250, 100 + i*100))
        
        for node_id, pos in zip(nodes, positions):
            node_configs.append({
                'id': node_id,
                'label': node_id,
                'x': pos[0],
                'y': pos[1],
                'r': 30
            })
        
        # Determine which nodes are affected
        affected_nodes = [start_node] if start_node != root_cause else []
        
        return jsonify({
            'name': env.state.current_task.task_name,
            'difficulty': env.state.current_task.difficulty,
            'error_log': env.state.current_task.error_log,
            'num_nodes': len(nodes),
            'nodes': nodes,
            'node_configs': node_configs,
            'root_cause': root_cause,
            'start_node': start_node,
            'affected_nodes': affected_nodes,
            'error': None
        })
    except Exception as e:
        print(f"Task error: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e), 'name': '', 'difficulty': '', 'error_log': '', 'num_nodes': 0, 'nodes': [], 'node_configs': [], 'root_cause': '', 'start_node': '', 'affected_nodes': []}), 500

@app.route('/run/<task_id>')
def run(task_id):
    try:
        from inference import DebugAgent
        from pipeline_debug_env import PipelineDebugEnv
        
        # Get task info first to get node_configs
        env = PipelineDebugEnv(task_id)
        env.reset()
        nodes = list(env.state.current_task.nodes.keys())
        root_cause_task = env.state.current_task.correct_root_cause
        start_node_task = env.state.current_task.start_node
        
        # Build node configuration with positions
        node_configs = []
        num_nodes = len(nodes)
        
        if num_nodes <= 3:
            positions = [(80 + i*130, 140) for i in range(num_nodes)]
        elif num_nodes <= 4:
            positions = [(60 + i*130, 140) for i in range(num_nodes)]
        else:
            left_nodes = (num_nodes + 1) // 2
            positions = []
            for i in range(left_nodes):
                positions.append((80, 100 + i*100))
            for i in range(num_nodes - left_nodes):
                positions.append((250, 100 + i*100))
        
        for node_id, pos in zip(nodes, positions):
            node_configs.append({
                'id': node_id,
                'label': node_id,
                'x': pos[0],
                'y': pos[1],
                'r': 30
            })
        
        agent = DebugAgent(task_id)
        result = agent.run()
        
        actions = result.get('actions', [])
        steps = []
        
        if isinstance(actions, list):
            for action in actions:
                if isinstance(action, str):
                    steps.append({'action': action, 'reward': None})
                else:
                    steps.append(action)
        
        predicted = result.get('predicted_root_cause', 'Unknown')
        actual = result.get('correct_root_cause', 'Unknown')
        grade = result.get('grade', 0.0)
        
        analysis = f"Predicted: {predicted}\\nActual: {actual}\\nGrade: {grade:.1%}"
        summary = f"Total Reward: {result.get('total_reward', 0):.2f}\\nSteps: {result.get('steps', 0)}\\nGrade: {grade:.1%}"
        
        return jsonify({
            'task_name': result.get('task_name', 'Unknown'),
            'root_cause': predicted,
            'failed_nodes': [predicted],
            'affected_nodes': result.get('affected_nodes', []),
            'total_errors': len(result.get('affected_nodes', [])) + 1,
            'steps': steps,
            'logs': '\\n'.join([s.get('action', str(s)) if isinstance(s, dict) else s for s in steps]),
            'analysis': analysis,
            'summary': summary,
            'node_configs': node_configs,
            'error': None
        })
    except Exception as e:
        print(f"Run error: {e}")
        traceback.print_exc()
        return jsonify({
            'task_name': '',
            'root_cause': '',
            'failed_nodes': [],
            'affected_nodes': [],
            'total_errors': 0,
            'steps': [],
            'logs': '',
            'analysis': '',
            'summary': '',
            'node_configs': [],
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("\n" + "="*60)
    print("[*] MeshClean Pipeline Debugging Environment (Enhanced)")
    print("="*60)
    print("\nStarting Enhanced UI...")
    print("Open browser: http://localhost:7860")
    print("Press Ctrl+C to stop\n")
    
    app.run(host='0.0.0.0', port=7860, debug=False, use_reloader=False)
