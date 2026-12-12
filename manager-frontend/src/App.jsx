
import { useEffect, useState } from "react";
import "./App.css";

const API = import.meta.env.VITE_STORE_API_URL;

function App() {
  const [analytics, setAnalytics] = useState(null);
  const [message, setMessage] = useState("");

  async function loadAnalytics() {
    try {
      const response = await fetch(`${API}/analytics`);

      if (!response.ok) {
        throw new Error("Could not load analytics");
      }

      setAnalytics(await response.json());
      setMessage("");

    } catch (error) {
      setMessage(error.message);
    }
  }

  useEffect(() => {
    loadAnalytics();
  }, []);

  return (
    <div className="app">

      <header>
        <h1>BEST BUY</h1>
        <p>Manager Dashboard</p>
      </header>

      <main>

        <div className="heading">
          <h2>Business Overview</h2>

          <button onClick={loadAnalytics}>
            Refresh Dashboard
          </button>
        </div>

        {message && <div className="message">{message}</div>}

        {analytics && (
          <>
            <div className="stats">

              <div className="card">
                <h3>Fulfilled Orders</h3>
                <p>{analytics.total_orders}</p>
              </div>

              <div className="card">
                <h3>Total Revenue</h3>
                <p>${analytics.revenue.toFixed(2)}</p>
              </div>

              <div className="card">
                <h3>Items Sold</h3>
                <p>{analytics.items_sold}</p>
              </div>

            </div>

            <section className="card">
              <h2>Product Performance</h2>

              <table>
                <thead>
                  <tr>
                    <th>Product</th>
                    <th>Units Sold</th>
                    <th>Revenue</th>
                  </tr>
                </thead>

                <tbody>
                  {analytics.products.map(product => (
                    <tr key={product.product_name}>
                      <td>{product.product_name}</td>
                      <td>{product.units_sold}</td>
                      <td>${product.revenue.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {analytics.products.length === 0 && (
                <p>No fulfilled sales yet.</p>
              )}
            </section>
          </>
        )}

      </main>

      <footer>
        Best Buy Business Intelligence
      </footer>

    </div>
  );
}

export default App;
