/**
 * CyberRAT — React Entry Point
 * Author: Syed Mubashir Ahmed Hashmi (20089221)
 */

import React from "react";
import ReactDOM from "react-dom/client";
import "./index.css";
import App from "./App";

// If you want to start measuring performance in your app, pass a function
const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
