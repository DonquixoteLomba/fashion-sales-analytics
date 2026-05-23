import { useState, useEffect } from "react";
import "./PinGate.css";

const CORRECT_PIN = "2015";
const STORAGE_KEY = "fsa_auth";

function PinGate({ children }) {
  const [authed, setAuthed] = useState(
    () => sessionStorage.getItem(STORAGE_KEY) === "1"
  );
  const [pin, setPin] = useState("");
  const [shake, setShake] = useState(false);
  const [error, setError] = useState(false);

  useEffect(() => {
    if (pin.length === 4) {
      if (pin === CORRECT_PIN) {
        sessionStorage.setItem(STORAGE_KEY, "1");
        setAuthed(true);
      } else {
        setShake(true);
        setError(true);
        setTimeout(() => {
          setShake(false);
          setError(false);
          setPin("");
        }, 600);
      }
    }
  }, [pin]);

  if (authed) return children;

  const handleDigit = (d) => {
    if (pin.length < 4) setPin((p) => p + d);
  };

  const handleDelete = () => setPin((p) => p.slice(0, -1));

  return (
    <div className="pin-screen">
      <div className={`pin-card ${shake ? "pin-shake" : ""}`}>
        <div className="pin-logo">📊</div>
        <h1 className="pin-title">Fashion Sales Analytics</h1>
        <p className="pin-subtitle">Введите PIN-код для входа</p>

        <div className="pin-dots">
          {[0, 1, 2, 3].map((i) => (
            <div
              key={i}
              className={`pin-dot ${i < pin.length ? "pin-dot--filled" : ""} ${error ? "pin-dot--error" : ""}`}
            />
          ))}
        </div>

        {error && <p className="pin-error">Неверный PIN</p>}

        <div className="pin-pad">
          {["1","2","3","4","5","6","7","8","9","","0","⌫"].map((d, idx) => {
            if (d === "") return <div key={idx} />;
            return (
              <button
                key={idx}
                className={`pin-key ${d === "⌫" ? "pin-key--del" : ""}`}
                onClick={() => d === "⌫" ? handleDelete() : handleDigit(d)}
              >
                {d}
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export default PinGate;
