import { useEffect, useState } from "react";
import API from "../api";
import "./Sales.css";

const PAGE_SIZE = 50;

function Sales() {
  const [sales, setSales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(0);

  // Inline confirm: id записи ожидающей подтверждения удаления
  const [confirmDeleteId, setConfirmDeleteId] = useState(null);
  const [confirmClearAll, setConfirmClearAll] = useState(false);

  const loadSales = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await API.get("/sales", {
        params: { limit: PAGE_SIZE, offset: page * PAGE_SIZE },
      });
      setSales(res.data);
    } catch (err) {
      console.error("Error loading sales:", err);
      setError("Не удалось загрузить данные продаж");
    } finally {
      setLoading(false);
    }
  };

  const deleteSale = async (id) => {
    try {
      await API.delete(`/sales/id/${id}`);
      setSales((prev) => prev.filter((s) => s.id !== id));
    } catch (err) {
      console.error("Delete error:", err);
      setError("Ошибка удаления записи");
    } finally {
      setConfirmDeleteId(null);
    }
  };

  const deleteAllSales = async () => {
    try {
      await API.delete("/sales/clear");
      setSales([]);
    } catch (err) {
      console.error("Delete all error:", err);
      setError("Ошибка удаления всех продаж");
    } finally {
      setConfirmClearAll(false);
    }
  };

  const formatDate = (dateString) =>
    new Date(dateString).toLocaleDateString("ru-RU");

  // Выручка текущей страницы (не всей базы — явно обозначаем)
  const pageRevenue = sales.reduce(
    (acc, sale) => acc + Number(sale.revenue), 0
  );

  const hasNextPage = sales.length === PAGE_SIZE;

  useEffect(() => {
    loadSales();
  }, [page]);

  if (loading) {
    return (
      <div className="sales">
        <h1>🛍 Продажи</h1>
        <div className="loading">Загрузка данных...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="sales">
        <h1>🛍 Продажи</h1>
        <div className="error-message">{error}</div>
        <button onClick={loadSales} className="retry-btn">
          Попробовать снова
        </button>
      </div>
    );
  }

  return (
    <div className="sales">
      <h1>🛍 Продажи</h1>

      <div className="sales-toolbar">
        {confirmClearAll ? (
          <div className="confirm-inline">
            <span>Удалить все продажи? Это необратимо.</span>
            <button
              className="confirm-yes-btn"
              onClick={deleteAllSales}
            >
              Да, удалить всё
            </button>
            <button
              className="confirm-no-btn"
              onClick={() => setConfirmClearAll(false)}
            >
              Отмена
            </button>
          </div>
        ) : (
          <button
            className="clear-btn"
            onClick={() => setConfirmClearAll(true)}
          >
            🧹 Очистить все продажи
          </button>
        )}
      </div>

      <div className="sales-summary">
        <div>
          <strong>Записей на странице:</strong> {sales.length}
        </div>
        <div>
          <strong>Выручка на странице:</strong>{" "}
          {pageRevenue.toLocaleString()}
        </div>
      </div>

      <div className="table-container">
        <table className="sales-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Дата</th>
              <th>Точка продаж</th>
              <th>Наличные</th>
              <th>Безнал</th>
              <th>Предоплата</th>
              <th>Аванс</th>
              <th>Выручка</th>
              <th>Действия</th>
            </tr>
          </thead>
          <tbody>
            {sales.map((item) => (
              <tr key={item.id}>
                <td>{item.sale_id}</td>
                <td>{formatDate(item.datetime)}</td>
                <td>{item.store_name || "—"}</td>
                <td>{Number(item.cash_amount || 0).toLocaleString()}</td>
                <td>{Number(item.card_amount || 0).toLocaleString()}</td>
                <td>{Number(item.prepayment_amount || 0).toLocaleString()}</td>
                <td>{Number(item.advance_amount || 0).toLocaleString()}</td>
                <td className="revenue">
                  {Number(item.revenue).toLocaleString()}
                </td>
                <td>
                  {confirmDeleteId === item.id ? (
                    <div className="confirm-cell">
                      <button
                        className="confirm-yes-btn"
                        onClick={() => deleteSale(item.id)}
                      >
                        Да
                      </button>
                      <button
                        className="confirm-no-btn"
                        onClick={() => setConfirmDeleteId(null)}
                      >
                        Нет
                      </button>
                    </div>
                  ) : (
                    <button
                      className="delete-btn"
                      onClick={() => setConfirmDeleteId(item.id)}
                      title="Удалить"
                    >
                      🗑
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {sales.length === 0 && (
          <p className="empty">Нет данных о продажах</p>
        )}
      </div>

      <div className="pagination">
        <button
          onClick={() => setPage((p) => Math.max(p - 1, 0))}
          disabled={page === 0}
        >
          ← Назад
        </button>
        <span>Страница {page + 1}</span>
        <button
          onClick={() => setPage((p) => p + 1)}
          disabled={!hasNextPage}
        >
          Вперёд →
        </button>
      </div>
    </div>
  );
}

export default Sales;
