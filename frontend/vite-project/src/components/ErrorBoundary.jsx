import { Component } from "react";

class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, info) {
    console.error("ErrorBoundary caught:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          padding: "30px",
          margin: "20px",
          background: "#ffebee",
          borderRadius: "12px",
          borderLeft: "4px solid #f44336",
          color: "#c62828",
        }}>
          <h3 style={{ marginTop: 0 }}>Что-то пошло не так</h3>
          <p style={{ fontSize: "14px" }}>
            {this.state.error?.message || "Неизвестная ошибка"}
          </p>
          <button
            onClick={() => this.setState({ hasError: false, error: null })}
            style={{
              padding: "8px 16px",
              background: "#e53935",
              color: "white",
              border: "none",
              borderRadius: "8px",
              cursor: "pointer",
              fontWeight: 500,
            }}
          >
            Попробовать снова
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

export default ErrorBoundary;
