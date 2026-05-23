import { useState, useEffect, useCallback } from "react";
import API from "../api";

function formatDate(dateStr) {
  if (!dateStr) return "";
  const [y, m, d] = dateStr.split("-");
  return `${d}.${m}.${y}`;
}

function EventsManager() {
  const [events, setEvents]       = useState([]);
  const [date, setDate]           = useState("");
  const [description, setDesc]    = useState("");
  const [loading, setLoading]     = useState(false);
  const [error, setError]         = useState(null);
  const [success, setSuccess]     = useState(null);
  const [confirmId, setConfirmId] = useState(null);
  const [open, setOpen]           = useState(false);

  const showSuccess = (msg) => {
    setSuccess(msg);
    setTimeout(() => setSuccess(null), 3000);
  };

  const loadEvents = useCallback(async () => {
    try {
      const res = await API.get("/events/");
      setEvents(res.data);
    } catch {
      // не критично
    }
  }, []);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!date || !description.trim()) {
      setError("Укажите дату и описание события");
      return;
    }
    try {
      setLoading(true);
      setError(null);
      await API.post("/events/", { date, description: description.trim() });
      setDate("");
      setDesc("");
      await loadEvents();
      showSuccess("Событие добавлено. Пересчитайте прогноз для учёта.");
    } catch (err) {
      setError(err.response?.data?.detail || "Ошибка при добавлении события");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    try {
      await API.delete(`/events/${id}`);
      setEvents((prev) => prev.filter((ev) => ev.id !== id));
      setConfirmId(null);
      showSuccess("Событие удалено");
    } catch {
      setError("Ошибка при удалении события");
    }
  };

  return (
    <div style={{
      background: "#fff",
      border: "1px solid #e5e7eb",
      borderRadius: 12,
      padding: "20px 24px",
      marginBottom: 24,
    }}>
      {/* Заголовок с кнопкой раскрытия */}
      <div
        style={{ display: "flex", alignItems: "center", justifyContent: "space-between", cursor: "pointer" }}
        onClick={() => setOpen((o) => !o)}
      >
        <div>
          <h2 style={{ margin: 0, fontSize: 18 }}>
            📌 События
          </h2>
          <p style={{ margin: "4px 0 0", fontSize: 13, color: "#6b7280" }}>
            Акции, распродажи, праздники — ML-модели учитывают их при прогнозировании
          </p>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          {events.length > 0 && (
            <span style={{
              background: "#dbeafe", color: "#1d4ed8",
              borderRadius: 20, padding: "2px 10px", fontSize: 13, fontWeight: 600,
            }}>
              {events.length}
            </span>
          )}
          <span style={{ fontSize: 20, color: "#9ca3af", userSelect: "none" }}>
            {open ? "▲" : "▼"}
          </span>
        </div>
      </div>

      {!open && events.length > 0 && (
        <div style={{ marginTop: 12, display: "flex", flexWrap: "wrap", gap: 8 }}>
          {events.slice(0, 5).map((ev) => (
            <span key={ev.id} style={{
              background: "#fef3c7", color: "#92400e",
              borderRadius: 6, padding: "3px 10px", fontSize: 12, fontWeight: 500,
            }}>
              📌 {formatDate(ev.date)} — {ev.description.length > 30
                ? ev.description.slice(0, 28) + "…"
                : ev.description}
            </span>
          ))}
          {events.length > 5 && (
            <span style={{ fontSize: 12, color: "#6b7280", alignSelf: "center" }}>
              +{events.length - 5} ещё
            </span>
          )}
        </div>
      )}

      {open && (
        <div style={{ marginTop: 20 }}>

          {/* Форма добавления */}
          <form onSubmit={handleAdd} style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 20 }}>
            <input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              required
              style={{
                padding: "8px 12px", borderRadius: 8,
                border: "1px solid #d1d5db", fontSize: 14,
                background: "#fff", cursor: "pointer",
              }}
            />
            <input
              type="text"
              placeholder="Описание: акция, распродажа, праздник..."
              value={description}
              onChange={(e) => setDesc(e.target.value)}
              maxLength={500}
              required
              style={{
                flex: 1, minWidth: 220,
                padding: "8px 12px", borderRadius: 8,
                border: "1px solid #d1d5db", fontSize: 14,
              }}
            />
            <button
              type="submit"
              disabled={loading}
              style={{
                padding: "8px 20px", borderRadius: 8,
                background: "#1976d2", color: "#fff",
                border: "none", fontSize: 14, fontWeight: 600,
                cursor: loading ? "not-allowed" : "pointer",
                opacity: loading ? 0.7 : 1,
                whiteSpace: "nowrap",
              }}
            >
              {loading ? "Добавление..." : "+ Добавить событие"}
            </button>
          </form>

          {error && (
            <div style={{
              background: "#fee2e2", color: "#991b1b",
              borderRadius: 8, padding: "10px 14px",
              fontSize: 14, marginBottom: 12,
            }}>
              {error}
            </div>
          )}

          {success && (
            <div style={{
              background: "#dcfce7", color: "#166534",
              borderRadius: 8, padding: "10px 14px",
              fontSize: 14, marginBottom: 12,
            }}>
              ✓ {success}
            </div>
          )}

          {/* Список событий */}
          {events.length === 0 ? (
            <p style={{ color: "#6b7280", fontSize: 14, margin: 0 }}>
              Событий пока нет. Добавьте акцию или праздник — модели учтут их при обучении.
            </p>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {events.map((ev) => (
                <div key={ev.id} style={{
                  display: "flex", alignItems: "center",
                  justifyContent: "space-between",
                  background: "#fffbeb",
                  border: "1px solid #fde68a",
                  borderRadius: 8, padding: "10px 14px",
                  gap: 12,
                }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 12, flex: 1, minWidth: 0 }}>
                    <span style={{
                      fontWeight: 700, fontSize: 13,
                      color: "#92400e", whiteSpace: "nowrap",
                    }}>
                      📌 {formatDate(ev.date)}
                    </span>
                    <span style={{
                      fontSize: 14, color: "#1c1917",
                      overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap",
                    }}>
                      {ev.description}
                    </span>
                  </div>

                  {/* Inline-подтверждение удаления */}
                  {confirmId === ev.id ? (
                    <div style={{ display: "flex", gap: 6, whiteSpace: "nowrap" }}>
                      <button
                        onClick={() => handleDelete(ev.id)}
                        style={{
                          padding: "4px 12px", borderRadius: 6,
                          background: "#dc2626", color: "#fff",
                          border: "none", fontSize: 13, cursor: "pointer", fontWeight: 600,
                        }}
                      >
                        Удалить
                      </button>
                      <button
                        onClick={() => setConfirmId(null)}
                        style={{
                          padding: "4px 12px", borderRadius: 6,
                          background: "#e5e7eb", color: "#374151",
                          border: "none", fontSize: 13, cursor: "pointer",
                        }}
                      >
                        Отмена
                      </button>
                    </div>
                  ) : (
                    <button
                      onClick={() => setConfirmId(ev.id)}
                      title="Удалить событие"
                      style={{
                        background: "none", border: "none",
                        cursor: "pointer", fontSize: 16, color: "#9ca3af",
                        padding: "2px 6px", borderRadius: 4,
                        flexShrink: 0,
                      }}
                    >
                      🗑
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}

          {events.length > 0 && (
            <p style={{ fontSize: 12, color: "#9ca3af", marginTop: 12, marginBottom: 0 }}>
              После добавления или удаления события нажмите «Сгенерировать прогноз» — модели пересчитаются с учётом изменений.
            </p>
          )}
        </div>
      )}
    </div>
  );
}

export default EventsManager;
