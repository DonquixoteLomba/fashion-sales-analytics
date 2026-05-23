function AIAnalysis({
  aiText
}) {

  if (!aiText) return null;

  return (

    <div className="ai-analysis">

      <h2>🧠 AI-анализ</h2>

      <p style={{
        whiteSpace: "pre-line"
      }}>
        {aiText}
      </p>

    </div>
  );
}

export default AIAnalysis;