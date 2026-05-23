import { useState, useEffect } from "react";

import API from "../api";

import "./Upload.css";


function QualityBadge({ value }) {
  const color =
    value === null ? "#94a3b8"
    : value < 5   ? "#16a34a"
    : value < 20  ? "#d97706"
    :               "#dc2626";
  return (
    <span style={{ color, fontWeight: 600 }}>
      {value === null ? "—" : `${value}%`}
    </span>
  );
}


function DataQualityBlock({ quality }) {
  if (!quality) return null;

  const noData = quality.total_rows === 0;

  return (
    <div className="data-quality-block">
      <h3>📋 О данных в базе</h3>

      {noData ? (
        <p className="dq-empty">Данных пока нет — загрузите первый файл.</p>
      ) : (
        <>
          <div className="dq-grid">
            <div className="dq-card">
              <span className="dq-label">Строк</span>
              <span className="dq-value">{quality.total_rows.toLocaleString("ru-RU")}</span>
            </div>
            <div className="dq-card">
              <span className="dq-label">Магазинов</span>
              <span className="dq-value">{quality.unique_stores}</span>
            </div>
            <div className="dq-card">
              <span className="dq-label">Товаров</span>
              <span className="dq-value">{quality.unique_products}</span>
            </div>
            <div className="dq-card">
              <span className="dq-label">Период</span>
              <span className="dq-value dq-period">
                {quality.date_from ?? "—"} — {quality.date_to ?? "—"}
              </span>
            </div>
          </div>

          <div className="dq-missing">
            <span className="dq-missing-title">Пропущенные значения:</span>
            <div className="dq-missing-row">
              <span>Товар не указан</span>
              <QualityBadge value={quality.missing_product_pct} />
            </div>
            <div className="dq-missing-row">
              <span>Магазин не указан</span>
              <QualityBadge value={quality.missing_store_pct} />
            </div>
            <div className="dq-missing-row">
              <span>Нулевая выручка</span>
              <QualityBadge value={quality.zero_revenue_pct} />
            </div>
          </div>
        </>
      )}
    </div>
  );
}


function Upload() {

  const [files, setFiles] = useState([]);

  const [loading, setLoading] = useState(false);

  const [errors, setErrors] = useState([]);

  const [uploadStats, setUploadStats] =
    useState(null);

  const [uploadProgress, setUploadProgress] =
    useState(0);

  const [quality, setQuality] = useState(null);

  const loadQuality = async () => {
    try {
      const res = await API.get("/analytics/data-quality");
      setQuality(res.data);
    } catch {
      // не критично — блок просто не отобразится
    }
  };

  useEffect(() => {
    loadQuality();
  }, []);


  const processFiles = (
    selectedFiles
  ) => {

    const validFiles = [];

    const validationErrors = [];

    for (const file of selectedFiles) {

      const ext =
        file.name
          .toLowerCase()
          .split(".")
          .pop();

      if (
        !["csv", "pdf"].includes(ext)
      ) {

        validationErrors.push(
          `Файл ${file.name} не поддерживается`
        );

        continue;
      }

      if (
        file.size >
        50 * 1024 * 1024
      ) {

        validationErrors.push(
          `Файл ${file.name} слишком большой`
        );

        continue;
      }

      validFiles.push(file);
    }

    setErrors(validationErrors);

    if (!validFiles.length) return;

    setFiles(prev => [
      ...prev,
      ...validFiles
    ]);
  };


  const handleFileSelect = (
    e
  ) => {

    const selectedFiles =
      Array.from(
        e.target.files
      );

    processFiles(selectedFiles);
  };


  const handleDrop = (e) => {

    e.preventDefault();

    const droppedFiles =
      Array.from(
        e.dataTransfer.files
      );

    processFiles(droppedFiles);
  };


  const removeFile = (
    index
  ) => {

    setFiles(prev =>
      prev.filter(
        (_, i) => i !== index
      )
    );
  };


  const clearFiles = () => {

    setFiles([]);

    setErrors([]);

    setUploadStats(null);

    setUploadProgress(0);
  };


  const handleUpload =
    async () => {

      if (!files.length) {

        setErrors([
          "Выберите файлы"
        ]);

        return;
      }

      try {

        setLoading(true);

        setErrors([]);

        setUploadStats(null);

        const formData =
          new FormData();

        files.forEach(file => {

          formData.append(
            "files",
            file
          );
        });

        const response =
          await API.post(
            "/sales/upload",
            formData,
            {
              headers: {
                "Content-Type":
                  "multipart/form-data"
              },

              onUploadProgress:
                (
                  progressEvent
                ) => {

                  const percent =
                    Math.round(
                      (
                        progressEvent.loaded
                        * 100
                      ) /
                      progressEvent.total
                    );

                  setUploadProgress(
                    percent
                  );
                }
            }
          );

        setUploadStats(
          response.data
        );

        setFiles([]);

        await loadQuality();

      } catch (err) {

        console.error(
          "Upload error:",
          err
        );

        if (
          err.response?.status === 400
        ) {

          setErrors([
            err.response.data.detail ||
            "Ошибка формата файла"
          ]);

        } else {

          setErrors([
            "Ошибка загрузки файлов"
          ]);
        }

      } finally {

        setLoading(false);
      }
    };


  return (

    <div className="upload">

      <div className="upload-container">

        <h2>
          📤 Загрузка данных
        </h2>


        {errors.length > 0 && (

          <div className="error-message">

            {errors.map(
              (err, index) => (

                <div key={index}>
                  {err}
                </div>
              )
            )}

          </div>
        )}


        {uploadStats && (
          <>
            <div className="upload-stats">

              <div className="stat-card">

                <h4>
                  Файлов
                </h4>

                <h2>
                  {
                    uploadStats.files_processed
                  }
                </h2>

              </div>

              <div className="stat-card">

                <h4>
                  Добавлено
                </h4>

                <h2>
                  {
                    uploadStats.inserted
                  }
                </h2>

              </div>

              <div className="stat-card">

                <h4>
                  Дубликатов
                </h4>

                <h2>
                  {
                    uploadStats.skipped_duplicates
                  }
                </h2>

              </div>

            </div>

            {uploadStats.warnings?.length > 0 && (
              <div className="warning-message">
                <strong>⚠ Предупреждения:</strong>
                {uploadStats.warnings.map((w, i) => (
                  <div key={i}>{w}</div>
                ))}
              </div>
            )}
          </>
        )}


        <div
          className="drop-zone"
          onDragOver={
            (e) =>
              e.preventDefault()
          }
          onDrop={handleDrop}
        >

          <label className="file-input-label">

            {files.length > 0 ? (

              <div className="file-list">

                {files.map(
                  (file, index) => (

                    <div
                      key={index}
                      className="file-item"
                    >

                      <div className="file-name">

                        📄
                        {" "}
                        {file.name}

                        {" "}
                        (
                        {
                          (
                            file.size /
                            1024 /
                            1024
                          ).toFixed(2)
                        }
                        {" "}
                        MB
                        )

                      </div>

                      <button
                        className="remove-btn"
                        onClick={() =>
                          removeFile(
                            index
                          )
                        }
                      >
                        ❌
                      </button>

                    </div>
                  )
                )}

              </div>

            ) : (

              <div>

                <div>
                  📄 Загрузите
                  кассовые PDF-отчёты
                  или CSV-файлы
                  продаж
                </div>

                <div className="file-hint">

                  Можно выбрать
                  несколько файлов
                  или перетащить их
                  мышкой

                </div>

              </div>
            )}

            <input
              type="file"
              accept=".csv,.pdf"
              multiple
              onChange={
                handleFileSelect
              }
              className="file-input"
            />

          </label>

        </div>


        {loading && (

          <div className="progress-wrapper">

            <div className="progress-bar">

              <div
                className="progress-fill"
                style={{
                  width:
                    `${uploadProgress}%`
                }}
              />

            </div>

            <div className="progress-text">

              {uploadProgress}%

            </div>

          </div>
        )}


        <div className="upload-actions">

          <button
            onClick={handleUpload}
            disabled={
              loading ||
              files.length === 0
            }
            className="upload-btn"
          >

            {loading
              ? "Загрузка..."
              : "Загрузить файлы"}

          </button>


          <button
            onClick={clearFiles}
            className="clear-files-btn"
          >

            Очистить

          </button>

        </div>


        <div className="info">

          <p>
            <strong>
              Поддерживаемые
              форматы:
            </strong>
          </p>

          <div className="format-item">
            <strong>CSV:</strong>
            <span>Выгрузка из кассовой системы со столбцами:</span>
            <code>
              № Пров., Время, Точка продаж,
              Сумма нал., Сумма безнал.,
              Сумма предоп., Сумма из аванса
            </code>
          </div>

          <div className="format-item">
            <strong>PDF:</strong>
            <span>
              Кассовые отчёты с таблицей продаж
              (формат 1С / POS-системы)
            </span>
          </div>

        </div>

      </div>

      <DataQualityBlock quality={quality} />

    </div>
  );
}

export default Upload;