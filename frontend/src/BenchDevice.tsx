import { useEffect, useRef } from 'react';

export default function BenchDevice({
  backendConnected,
  onActivityChange,
}: {
  backendConnected: boolean;
  onActivityChange: (active: boolean) => void;
}) {
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const activityCallbackRef = useRef(onActivityChange);

  useEffect(() => {
    activityCallbackRef.current = onActivityChange;
  }, [onActivityChange]);

  useEffect(() => {
    const frameWindow = iframeRef.current?.contentWindow;

    const handleMessage = (event: MessageEvent) => {
      // 仅接收当前 iframe 发来的同源台架消息
      if (event.origin !== window.location.origin) return;
      if (!frameWindow || event.source !== frameWindow) return;
      const data = event.data as { type?: unknown; connected?: unknown } | null;
      if (!data || data.type !== 'tvc-bench-link') return;
      activityCallbackRef.current(Boolean(data.connected));
    };

    window.addEventListener('message', handleMessage);
    return () => {
      window.removeEventListener('message', handleMessage);
      // 卸载时通知 iframe 停止原生台架通信
      frameWindow?.postMessage(
        { type: 'tvc-bench-stop' },
        window.location.origin,
      );
      activityCallbackRef.current(false);
    };
  }, []);

  useEffect(() => {
    // 后端断线时通知 iframe 停止台架活动
    if (!backendConnected) {
      iframeRef.current?.contentWindow?.postMessage(
        { type: 'tvc-bench-stop' },
        window.location.origin,
      );
    }
  }, [backendConnected]);

  return (
    <section className="panel">
      <h2>双环台架飞控</h2>
      <p>原生台架协议</p>
      <iframe
        ref={iframeRef}
        title="双环台架控制台"
        src="/bench-console/"
        allow="serial"
        width="100%"
        height={900}
        style={{ border: 0 }}
      />
    </section>
  );
}
