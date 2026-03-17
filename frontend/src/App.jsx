import React, { useState, useEffect } from 'react';
import mqtt from 'mqtt';
import { Activity, AlertTriangle, CheckCircle, Package, History } from 'lucide-react';

function App() {
  const [data, setData] = useState({ status: 'OFFLINE', piezas: 0, diagnostico: '' });
  const [historial, setHistorial] = useState([]); // Nuevo estado para la lista de fallos

  useEffect(() => {
    const client = mqtt.connect('ws://localhost:9001');

    client.on('connect', () => {
      client.subscribe('aegis/telemetria/vision');
      client.subscribe('aegis/critico/emergencia');
    });

    client.on('message', (topic, message) => {
      const payload = JSON.parse(message.toString());
      setData(prev => ({ ...prev, ...payload }));

      // Si es una emergencia, lo agregamos al historial visual
      if (topic === 'aegis/critico/emergencia') {
        const nuevoFallo = {
          id: Date.now(),
          ts: new Date().toLocaleTimeString(),
          diagnostico: payload.diagnostico
        };
        // Guardamos solo los últimos 5 para no saturar la pantalla
        setHistorial(prev => [nuevoFallo, ...prev].slice(0, 5));
      }
    });

    return () => client.end();
  }, []);

  const isError = data.event === 'FALLA' || data.status === 'OFFLINE';

  return (
    <div className={`min-h-screen p-8 transition-colors duration-500 ${isError ? 'bg-red-950 text-red-100' : 'bg-slate-950 text-slate-100'}`}>
      <header className="mb-8 flex justify-between items-center border-b border-slate-800 pb-4">
        <h1 className="text-2xl font-bold tracking-tighter uppercase italic">Aegis Industrial <span className="text-blue-500">v1.0</span></h1>
        <div className="flex items-center gap-2">
          <Activity className={isError ? 'animate-pulse text-red-500' : 'text-green-500'} />
          <span className="font-mono text-sm">{new Date().toLocaleTimeString()}</span>
        </div>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-slate-900/80 p-6 rounded-xl border border-slate-800">
          <h2 className="text-sm font-bold text-slate-400 uppercase mb-2">Estado</h2>
          <p className="text-3xl font-black">{isError ? 'FALLA CRÍTICA' : 'SISTEMA NOMINAL'}</p>
        </div>
        <div className="bg-slate-900/80 p-6 rounded-xl border border-slate-800">
          <h2 className="text-sm font-bold text-slate-400 uppercase mb-2">Piezas Detectadas</h2>
          <p className="text-5xl font-black">{data.piezas}</p>
        </div>
        <div className="bg-slate-900/80 p-6 rounded-xl border border-slate-800">
          <h2 className="text-sm font-bold text-slate-400 uppercase mb-2">Conectividad</h2>
          <p className="text-xl font-mono text-blue-400">Broker: 9001 (WS)</p>
        </div>
      </div>

      {/* HISTORIAL EN TIEMPO REAL */}
      <div className="bg-slate-900/80 p-6 rounded-xl border border-slate-800">
        <h2 className="text-lg font-bold mb-4 flex items-center gap-2 uppercase tracking-widest">
          <History size={20} className="text-yellow-500" /> Log de Eventos Recientes
        </h2>
        <div className="space-y-3">
          {historial.length === 0 ? (
            <p className="text-slate-500 italic">No se registran anomalías en el ciclo actual...</p>
          ) : (
            historial.map(f => (
              <div key={f.id} className="flex gap-4 p-3 bg-black/40 border-l-4 border-red-600 rounded">
                <span className="font-mono text-red-400 whitespace-nowrap">[{f.ts}]</span>
                <span className="text-sm uppercase font-semibold text-slate-300">{f.diagnostico}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default App;