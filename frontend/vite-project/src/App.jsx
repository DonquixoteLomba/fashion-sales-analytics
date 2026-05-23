import { BrowserRouter as Router, Routes, Route, NavLink } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import Sales from "./pages/Sales";
import PinGate from "./components/PinGate";
import "./App.css";

function App() {
  return (
    <PinGate>
    <Router>
      <div className="app">
        <nav className="nav">
          <NavLink to="/" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            Dashboard
          </NavLink>
          <NavLink to="/sales" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            Продажи
          </NavLink>
          <NavLink to="/upload" className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
            Загрузка данных
          </NavLink>
        </nav>

        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/sales" element={<Sales />} />
          <Route path="/upload" element={<Upload />} />
        </Routes>
      </div>
    </Router>
    </PinGate>
  );
}

export default App;
