function Filters({
  fromDate,
  toDate,
  setFromDate,
  setToDate,
  applyFilters
}) {

  return (

    <div className="filters">

      <div className="filter-group">

        <label>Дата от</label>

        <input
          type="date"
          value={fromDate}
          onChange={(e) =>
            setFromDate(e.target.value)
          }
        />

      </div>

      <div className="filter-group">

        <label>Дата до</label>

        <input
          type="date"
          value={toDate}
          onChange={(e) =>
            setToDate(e.target.value)
          }
        />

      </div>

      <button
        onClick={applyFilters}
        className="filter-btn"
      >
        Применить фильтры
      </button>

    </div>
  );
}

export default Filters;