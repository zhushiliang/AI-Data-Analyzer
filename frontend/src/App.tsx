import React, { useState, useRef, useEffect } from 'react';

interface Dataset {
  id: number;
  filename: string;
  row_count: number;
  columns?: Record<string, any>;
  preview?: any[];
  anomalies?: any[];
}

interface AgentStatus {
  id: string;
  name: string;
  icon: string;
  status: 'idle' | 'processing' | 'done';
}

const agentColors: Record<string, string> = {
  cleaner: '#8b5cf6',
  analyzer: '#3b82f6',
  visualizer: '#06b6d4',
  reporter: '#10b981',
};

export default function App() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState<Dataset | null>(null);
  const [question, setQuestion] = useState('');
  const [report, setReport] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [activeTab, setActiveTab] = useState<'upload' | 'data' | 'analyze'>('upload');
  const [agentStatuses, setAgentStatuses] = useState<Record<string, AgentStatus>>({});

  const [csvText, setCsvText] = useState(`name,age,salary,department,performance
张三,28,12000,Engineering,A
李四,35,18000,Marketing,B
王五,42,25000,Engineering,A
赵六,31,15000,Sales,C
钱七,29,13000,Engineering,B
孙八,38,22000,Marketing,A
周九,45,30000,Engineering,A
吴十,26,11000,Sales,B
郑十一,33,16000,Marketing,C
冯十二,27,12500,Engineering,A`);

  const resetAgents = () => {
    setAgentStatuses({
      cleaner: { id: 'cleaner', name: 'Data Cleaner', icon: '🧹', status: 'idle' },
      analyzer: { id: 'analyzer', name: 'Analyzer', icon: '📊', status: 'idle' },
      visualizer: { id: 'visualizer', name: 'Visualizer', icon: '📈', status: 'idle' },
      reporter: { id: 'reporter', name: 'Reporter', icon: '📝', status: 'idle' },
    });
  };

  useEffect(() => { resetAgents(); }, []);

  useEffect(() => {
    fetch('/api/data').then(r => r.json()).then(d => setDatasets(d.datasets || []));
  }, []);

  const updateAgent = (id: string, status: AgentStatus['status']) => {
    setAgentStatuses(prev => ({ ...prev, [id]: { ...prev[id], status } }));
  };

  const handleUpload = async () => {
    const blob = new Blob([csvText], { type: 'text/csv' });
    const file = new File([blob], 'data.csv', { type: 'text/csv' });
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch('/api/data/upload', { method: 'POST', body: formData });
      const data = await res.json();
      setSelectedDataset(data);
      setDatasets(prev => [data, ...prev]);
      setActiveTab('data');
    } catch (err: any) {
      alert(`上传失败: ${err.message}`);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedDataset || !question.trim() || isAnalyzing) return;
    setIsAnalyzing(true);
    setReport('');
    resetAgents();

    try {
      const res = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dataset_id: selectedDataset.id, question: question.trim() }),
      });
      const reader = res.body?.getReader();
      if (!reader) throw new Error('No reader');
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          try {
            const event = JSON.parse(line.slice(6));
            switch (event.type) {
              case 'step_start':
                updateAgent(event.data.agent_id, 'processing');
                break;
              case 'step_complete':
                updateAgent(event.data.agent_id, 'done');
                break;
              case 'step_chunk':
                setReport(prev => prev + event.data.chunk);
                break;
              case 'done':
                setReport(event.data.report || '');
                break;
            }
          } catch {}
        }
      }
    } catch (err: any) {
      setReport(`错误: ${err.message}`);
    }

    setIsAnalyzing(false);
    setTimeout(resetAgents, 2000);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      <header style={{
        height: 56, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '0 24px', borderBottom: '1px solid rgba(255,255,255,0.06)',
        background: 'rgba(10,10,26,0.8)', backdropFilter: 'blur(20px)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div style={{
            width: 32, height: 32, borderRadius: 8,
            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: 14, fontWeight: 700, color: '#fff',
          }}>DA</div>
          <span style={{ fontWeight: 600, fontSize: 16 }}>AI Data Analyzer</span>
        </div>
        <div style={{ display: 'flex', gap: 4 }}>
          {(['upload', 'data', 'analyze'] as const).map(tab => (
            <button key={tab} onClick={() => setActiveTab(tab)} style={{
              padding: '6px 16px', borderRadius: 8, fontSize: 13, cursor: 'pointer', border: 'none',
              background: activeTab === tab ? 'rgba(99,102,241,0.2)' : 'transparent',
              color: activeTab === tab ? '#a5b4fc' : '#888',
            }}>
              {tab === 'upload' ? '上传数据' : tab === 'data' ? '数据概览' : '分析'}
            </button>
          ))}
        </div>
        <div style={{ width: 80 }} />
      </header>

      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {/* Sidebar */}
        <aside style={{
          width: 240, borderRight: '1px solid rgba(255,255,255,0.06)',
          background: 'rgba(10,10,26,0.6)', padding: 16, display: 'flex', flexDirection: 'column', gap: 12,
        }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: '#555', textTransform: 'uppercase', letterSpacing: '0.1em' }}>Agent 状态</div>
          {Object.values(agentStatuses).map(a => (
            <div key={a.id} style={{
              display: 'flex', alignItems: 'center', gap: 10, padding: '10px 12px', borderRadius: 10,
              background: a.status === 'processing' ? `${agentColors[a.id]}11` : 'transparent',
              border: `1px solid ${a.status === 'processing' ? agentColors[a.id] + '33' : 'transparent'}`,
            }}>
              <div style={{
                width: 32, height: 32, borderRadius: 8,
                background: `${agentColors[a.id]}22`,
                display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 16,
              }}>{a.icon}</div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 13, fontWeight: 500 }}>{a.name}</div>
                <div style={{
                  fontSize: 11,
                  color: a.status === 'processing' ? agentColors[a.id] : a.status === 'done' ? '#10b981' : '#666',
                }}>
                  {a.status === 'processing' ? '处理中...' : a.status === 'done' ? '完成' : '等待中'}
                </div>
              </div>
              <div style={{
                width: 6, height: 6, borderRadius: '50%',
                background: a.status === 'processing' ? agentColors[a.id] : a.status === 'done' ? '#10b981' : '#555',
                boxShadow: a.status === 'processing' ? `0 0 8px ${agentColors[a.id]}` : 'none',
                animation: a.status === 'processing' ? 'pulse 1s infinite' : undefined,
              }} />
            </div>
          ))}

          <div style={{ marginTop: 'auto', borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: 12 }}>
            <div style={{ fontSize: 11, color: '#555', marginBottom: 8 }}>已上传数据</div>
            {datasets.length === 0 ? (
              <div style={{ fontSize: 12, color: '#444' }}>暂无数据</div>
            ) : (
              datasets.map(d => (
                <div key={d.id} onClick={() => { setSelectedDataset(d); setActiveTab('data'); }}
                  style={{
                    fontSize: 12, color: '#888', padding: '6px 8px', borderRadius: 6, cursor: 'pointer',
                    background: selectedDataset?.id === d.id ? 'rgba(99,102,241,0.1)' : 'transparent',
                    marginBottom: 4,
                  }}>
                  📊 {d.filename} <span style={{ color: '#555' }}>({d.row_count} rows)</span>
                </div>
              ))
            )}
          </div>
        </aside>

        {/* Main */}
        <main style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          {activeTab === 'upload' && (
            <div style={{ flex: 1, padding: 24, overflowY: 'auto' }}>
              <h2 style={{ fontSize: 18, fontWeight: 600, marginBottom: 20 }}>上传 CSV 数据</h2>
              <div style={{
                padding: 20, borderRadius: 12, background: 'rgba(255,255,255,0.03)',
                border: '1px solid rgba(255,255,255,0.08)', marginBottom: 16,
              }}>
                <textarea
                  value={csvText}
                  onChange={e => setCsvText(e.target.value)}
                  className="code-font"
                  style={{
                    width: '100%', height: 300, padding: 12, borderRadius: 8,
                    border: '1px solid rgba(255,255,255,0.1)', background: '#0d1117',
                    color: '#c9d1d9', fontSize: 12, outline: 'none', resize: 'vertical',
                    lineHeight: 1.6, tabSize: 2,
                  }}
                  placeholder="粘贴 CSV 数据..."
                />
              </div>
              <button onClick={handleUpload} style={{
                padding: '10px 24px', borderRadius: 8,
                background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
                color: '#fff', border: 'none', fontSize: 14, fontWeight: 500, cursor: 'pointer',
              }}>上传并解析</button>
            </div>
          )}

          {activeTab === 'data' && selectedDataset && (
            <div style={{ flex: 1, padding: 24, overflowY: 'auto' }}>
              <h2 style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>数据概览</h2>
              <div style={{ fontSize: 13, color: '#888', marginBottom: 20 }}>
                {selectedDataset.filename} | {selectedDataset.row_count} 行
              </div>

              {selectedDataset.columns && (
                <div style={{ marginBottom: 24 }}>
                  <h3 style={{ fontSize: 14, fontWeight: 500, marginBottom: 12 }}>列信息</h3>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 10 }}>
                    {Object.entries(selectedDataset.columns).map(([name, info]: [string, any]) => (
                      <div key={name} style={{
                        padding: 12, borderRadius: 10, background: 'rgba(255,255,255,0.03)',
                        border: '1px solid rgba(255,255,255,0.06)',
                      }}>
                        <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 4 }}>{name}</div>
                        <div style={{ fontSize: 11, color: '#888' }}>
                          {info.type === 'numeric' ? (
                            <>数值 | μ={info.stats?.mean} σ={info.stats?.std}</>
                          ) : (
                            <>文本 | {info.top_values?.length || 0} 种值</>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {selectedDataset.preview && (
                <div>
                  <h3 style={{ fontSize: 14, fontWeight: 500, marginBottom: 12 }}>数据预览（前 5 行）</h3>
                  <div style={{ overflowX: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 12 }}>
                      <thead>
                        <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                          {Object.keys(selectedDataset.preview[0] || {}).map(k => (
                            <th key={k} style={{ padding: '8px 12px', textAlign: 'left', color: '#888', fontWeight: 500 }}>{k}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {selectedDataset.preview.map((row, i) => (
                          <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                            {Object.values(row).map((v, j) => (
                              <td key={j} style={{ padding: '8px 12px', color: '#c0c0e0' }}>{String(v)}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          )}

          {activeTab === 'analyze' && (
            <>
              <div style={{ padding: 16, borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                <div style={{ display: 'flex', gap: 8 }}>
                  <input
                    value={question}
                    onChange={e => setQuestion(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && handleAnalyze()}
                    placeholder="输入分析问题，如：分析各部门薪资分布..."
                    disabled={isAnalyzing}
                    style={{
                      flex: 1, padding: '10px 14px', borderRadius: 10,
                      border: '1px solid rgba(255,255,255,0.1)', background: 'rgba(255,255,255,0.03)',
                      color: '#fff', fontSize: 14, outline: 'none',
                    }}
                  />
                  <button onClick={handleAnalyze} disabled={isAnalyzing || !selectedDataset} style={{
                    padding: '10px 20px', borderRadius: 8,
                    background: isAnalyzing ? '#555' : 'linear-gradient(135deg, #6366f1, #8b5cf6)',
                    color: '#fff', border: 'none', fontSize: 13, fontWeight: 500,
                    cursor: isAnalyzing ? 'not-allowed' : 'pointer',
                  }}>{isAnalyzing ? '分析中...' : '开始分析'}</button>
                </div>
              </div>
              <div style={{ flex: 1, overflowY: 'auto', padding: 24 }}>
                {report ? (
                  <div style={{ fontSize: 14, lineHeight: 1.8, color: '#c0c0e0', whiteSpace: 'pre-wrap' }}>{report}</div>
                ) : (
                  <div style={{ textAlign: 'center', color: '#555', marginTop: 60 }}>
                    <div style={{ fontSize: 40, marginBottom: 12 }}>📊</div>
                    <div style={{ fontSize: 13 }}>输入分析问题，4 个 Agent 协作分析</div>
                  </div>
                )}
              </div>
            </>
          )}
        </main>
      </div>
    </div>
  );
}
