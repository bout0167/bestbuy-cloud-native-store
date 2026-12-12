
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

      const data = await response.json();

      setAnalytics(data);
      setMessage("");
    } catch (error) {
      console.error("Analytics loading failed:", error);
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
                <h3>Orders Created</h3>
                <p>{analytics.orders_created}</p>
              </div>

              <div className="card">
                <h3>Fulfilled Orders</h3>
                <p>{analytics.fulfilled_orders}</p>
              </div>

              <div className="card">
                <h3>Total Revenue</h3>
                <p>${Number(analytics.revenue || 0).toFixed(2)}</p>
              </div>

              <div className="card">
                <h3>Items Sold</h3>
                <p>{analytics.items_sold}</p>
              </div>
            </div>

            <section className="card">
              <h2 color="#172554">Product Performance</h2>

              {analytics.product_performance?.length > 0 ? (
                <table>
                  <thead>
                    <tr>
                      <th>Product</th>
                      <th>Units Sold</th>
                      <th>Revenue</th>
                    </tr>
                  </thead>

                  <tbody>
                    {analytics.product_performance.map((product) => (
                      <tr key={product.product_id}>
                        <td>{product.product_name}</td>
                        <td>{product.quantity_sold}</td>
                        <td>
                          ${Number(product.revenue || 0).toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p>No product sales available yet.</p>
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
