type Mood = "happy" | "sad" | "neutral";

interface DaggieProps {
  mood?: Mood;
}

/** CSS string that will be injected into <head> once */
const DAGGIE_STYLES = `
.daggie-root {
  position: relative;
  width: 180px;
  height: 220px;
  margin: 16px 0;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
}

/* chat bubble */
.daggie-bubble {
  position: absolute;
  top: -28px;
  left: 50%;
  transform: translateX(-50%);
  background: #111827;
  color: #e5e7eb;
  border-radius: 10px;
  padding: 4px 8px;
  font-size: 11px;
  white-space: nowrap;
  border: 1px solid #374151;
  z-index: 10;
}

/* soft shadow */
.daggie-shadow {
  position: absolute;
  bottom: 0;
  left: 50%;
  width: 90px;
  height: 16px;
  transform: translateX(-50%);
  background: radial-gradient(circle, rgba(0, 0, 0, 0.35), transparent 70%);
  border-radius: 50%;
}

/* body */
.daggie-body {
  position: absolute;
  bottom: 40px;
  left: 50%;
  width: 90px;
  height: 100px;
  transform: translateX(-50%);
  background: radial-gradient(circle at 30% 20%, #42c5ff, #0076a8);
  border-radius: 45px 45px 35px 35px;
}

/* belly */
.daggie-belly {
  position: absolute;
  bottom: 10px;
  left: 50%;
  width: 40px;
  height: 50px;
  transform: translateX(-50%);
  background: #ffe9c8;
  border-radius: 50%;
}

/* chest streaks */
.daggie-streak {
  position: absolute;
  width: 16px;
  height: 26px;
  background: #7af1ff;
  border-radius: 50% 50% 50% 0;
  opacity: 0.85;
}
.daggie-streak-1 {
  top: 28px;
  left: 26px;
  transform: rotate(-20deg);
}
.daggie-streak-2 {
  top: 30px;
  right: 24px;
  transform: rotate(20deg);
}

/* legs */
.daggie-leg {
  position: absolute;
  bottom: 12px;
  width: 40px;
  height: 40px;
  background: #0076a8;
  border-radius: 25px;
}
.daggie-leg-left {
  left: 52px;
}
.daggie-leg-right {
  right: 52px;
}

/* tail */
.daggie-tail {
  position: absolute;
  bottom: 60px;
  right: 20px;
  width: 80px;
  height: 60px;
  border-radius: 40px;
  border: 12px solid #0076a8;
  border-left-color: transparent;
  border-bottom-color: transparent;
  transform: rotate(-15deg);
  transform-origin: 0% 100%;
}

/* tail tip / propeller */
.daggie-tail-tip {
  position: absolute;
  right: -8px;
  top: -16px;
  width: 40px;
  height: 40px;
  transform-origin: 50% 50%;
}

/* propeller blades */
.daggie-blade {
  position: absolute;
  width: 20px;
  height: 26px;
  border-radius: 10px;
  transform-origin: 50% 90%;
}
.blade-red {
  background: #ff5b4d;
  left: 10px;
  top: 0;
}
.blade-green {
  background: #37c56a;
  left: -2px;
  top: 10px;
  transform: rotate(-90deg);
}
.blade-blue {
  background: #1f8cd6;
  left: 22px;
  top: 10px;
  transform: rotate(90deg);
}
.blade-teal {
  background: #0bbca8;
  left: 10px;
  top: 22px;
  transform: rotate(180deg);
}

/* head */
.daggie-head {
  position: absolute;
  top: 10px;
  left: 50%;
  width: 120px;
  height: 110px;
  transform: translateX(-50%);
  background: radial-gradient(circle at 30% 20%, #4bd3ff, #0076a8);
  border-radius: 60px;
}

/* ears */
.daggie-ear {
  position: absolute;
  width: 40px;
  height: 50px;
  background: #0076a8;
  border-radius: 20px 20px 0 0;
}
.ear-left {
  left: 6px;
  top: -18px;
  transform: rotate(-12deg);
}
.ear-right {
  right: 6px;
  top: -18px;
  transform: rotate(12deg);
}
.ear-inner {
  position: absolute;
  inset: 8px;
  background: #ff8b8b;
  border-radius: 16px 16px 0 0;
}

/* hair tuft */
.daggie-hair {
  position: absolute;
  top: 16px;
  left: 50%;
  width: 40px;
  height: 26px;
  transform: translateX(-50%);
  background: #0076a8;
  border-radius: 40px 40px 10px 10px;
}

/* face */
.daggie-face {
  position: absolute;
  inset: 26px 16px 10px 16px;
  background: #ffe9c8;
  border-radius: 40px;
}

/* eyes */
.daggie-eye {
  position: absolute;
  top: 14px;
  width: 20px;
  height: 26px;
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
}
.eye-left {
  left: 16px;
}
.eye-right {
  right: 16px;
}
.eye-pupil {
  position: absolute;
  top: 8px;
  left: 8px;
  width: 10px;
  height: 14px;
  background: #111;
  border-radius: 6px;
}
.eye-highlight {
  position: absolute;
  top: 6px;
  left: 6px;
  width: 5px;
  height: 5px;
  background: #ffffff;
  border-radius: 50%;
}

/* nose */
.daggie-nose {
  position: absolute;
  top: 30px;
  left: 50%;
  width: 10px;
  height: 8px;
  transform: translateX(-50%);
  background: #111;
  border-radius: 50%;
}

/* DEFAULT mouth (neutral/happy) */
.daggie-mouth {
  position: absolute;
  top: 38px;
  left: 50%;
  width: 32px;
  height: 22px;
  transform: translateX(-50%);
  border-radius: 0 0 32px 32px;  /* smile shape */
  border: 3px solid #111;
  border-top: none;
  background: #ff7777;
}

/* SAD mouth override */
.daggie-mood-sad .daggie-mouth {
  top: 42px;
  height: 18px;
  width: 32px;

  border: 3px solid #111;
  border-bottom: none;
  border-radius: 32px 32px 0 0;  /* frown */

  background: #ff9999;

  transform: translateX(-50%);  /* IMPORTANT: no rotation */
}

/* tears */
.daggie-tear {
  position: absolute;
  width: 8px;
  height: 14px;
  border-radius: 50%;
  background: linear-gradient(to bottom, #bbdefb, #64b5f6, #1976d2);
  opacity: 0.9;
  animation: daggie-tear-drop 0.9s ease-in-out infinite;
}
.tear-left {
  top: 80px;
  left: 70px;
}
.tear-right {
  top: 80px;
  right: 70px;
  animation-delay: 0.25s;
}

/* ---------- ANIMATIONS ---------- */

@keyframes daggie-idle-breathe {
  0%,100% { transform: translateX(-50%) translateY(0); }
  50%     { transform: translateX(-50%) translateY(-3px); }
}

@keyframes daggie-bounce-happy {
  0%,100% { transform: translateX(-50%) translateY(0); }
  50%     { transform: translateX(-50%) translateY(-8px); }
}

@keyframes daggie-bounce-legs {
  0%,100% { transform: translateY(0); }
  50%     { transform: translateY(-4px); }
}

@keyframes daggie-tail-wag {
  0%,100% { transform: rotate(-15deg); }
  50%     { transform: rotate(10deg); }
}

@keyframes daggie-propeller-spin {
  0%   { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@keyframes daggie-sad-bob {
  0%,100% { transform: translateX(-50%) translateY(2px); }
  50%     { transform: translateX(-50%) translateY(6px); }
}

@keyframes daggie-tear-drop {
  0%   { transform: translateY(0); opacity: 1; }
  70%  { transform: translateY(10px); opacity: 0.3; }
  100% { transform: translateY(0); opacity: 0; }
}

@keyframes daggie-blink {
  0%,8%,100% { transform: scaleY(1); }
  4%         { transform: scaleY(0.15); }
}

/* ---------- MOOD HOOKS ---------- */

.daggie-mood-neutral .daggie-head,
.daggie-mood-neutral .daggie-body {
  animation: daggie-idle-breathe 2.5s ease-in-out infinite;
}
.daggie-mood-neutral .daggie-tail {
  animation: daggie-tail-wag 2.6s ease-in-out infinite;
}
.daggie-mood-neutral .daggie-eye {
  animation: daggie-blink 4s ease-in-out infinite;
}

.daggie-mood-happy .daggie-head,
.daggie-mood-happy .daggie-body {
  animation: daggie-bounce-happy 1s ease-in-out infinite;
}
.daggie-mood-happy .daggie-leg {
  animation: daggie-bounce-legs 0.9s ease-in-out infinite;
}
.daggie-mood-happy .daggie-tail {
  animation: daggie-tail-wag 0.6s ease-in-out infinite;
}
.daggie-mood-happy .daggie-tail-tip {
  animation: daggie-propeller-spin 0.5s linear infinite;
}
.daggie-mood-happy .daggie-head,
.daggie-mood-happy .daggie-body {
  filter: saturate(1.2);
}
.daggie-mood-happy .daggie-eye {
  animation: daggie-blink 3s ease-in-out infinite;
}

.daggie-mood-sad .daggie-head,
.daggie-mood-sad .daggie-body {
  animation: daggie-sad-bob 1.8s ease-in-out infinite;
  filter: saturate(0.8) brightness(0.9);
}
.daggie-mood-sad .daggie-tail {
  animation: daggie-tail-wag 1.5s ease-in-out infinite;
}
.daggie-mood-sad .daggie-eye {
  animation: daggie-blink 5s ease-in-out infinite;
}

`;

let daggieStylesInjected = false;

function ensureDaggieStyles() {
  if (daggieStylesInjected) return;
  if (typeof document === "undefined") return;

  const style = document.createElement("style");
  style.textContent = DAGGIE_STYLES;
  document.head.appendChild(style);
  daggieStylesInjected = true;
}

export default function Daggie({ mood = "neutral" }: DaggieProps) {
  ensureDaggieStyles();

  return (
    <div className={`daggie-root daggie-mood-${mood}`}>
      <div className="daggie-shadow" />

      <div className="daggie-body">
        <div className="daggie-belly" />
        <div className="daggie-streak daggie-streak-1" />
        <div className="daggie-streak daggie-streak-2" />
      </div>

      <div className="daggie-leg daggie-leg-left" />
      <div className="daggie-leg daggie-leg-right" />

      <div className="daggie-tail">
        <div className="daggie-tail-tip">
          <div className="daggie-blade blade-red" />
          <div className="daggie-blade blade-green" />
          <div className="daggie-blade blade-blue" />
          <div className="daggie-blade blade-teal" />
        </div>
      </div>

      <div className="daggie-head">
        <div className="daggie-ear ear-left">
          <div className="ear-inner" />
        </div>
        <div className="daggie-ear ear-right">
          <div className="ear-inner" />
        </div>
        <div className="daggie-hair" />

        <div className="daggie-face">
          <div className="daggie-eye eye-left">
            <div className="eye-pupil" />
            <div className="eye-highlight" />
          </div>
          <div className="daggie-eye eye-right">
            <div className="eye-pupil" />
            <div className="eye-highlight" />
          </div>

          <div className="daggie-nose" />
          <div className="daggie-mouth" />
        </div>
      </div>

      {mood === "sad" && (
        <>
          <div className="daggie-tear tear-left" />
          <div className="daggie-tear tear-right" />
        </>
      )}
    </div>
  );
}
