import { useEffect, useState } from "react";
import "./App.css";

const STORE_API = import.meta.env.VITE_STORE_API_URL;
const FULFILLMENT_API = import.meta.env.VITE_FULFILLMENT_API_URL;

function App() {
  const [page, setPage] = useState("customer");
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [analytics, setAnalytics] = useState(null);

  const [customer, setCustomer] = useState("");
  const [productId, setProductId] = useState("");
  const [quantity, setQuantity] = useState(1);

  const [message, setMessage] = useState("");

  async function loadProducts() {
    const response = await fetch(`${STORE_API}/products`);
    if (!response.ok) throw new Error("Could not load products");
    setProducts(await response.json());
  }

  async function loadOrders() {
    const response = await fetch(`${STORE_API}/orders`);
    if (!response.ok) throw new Error("Could not load orders");
    setOrders(await response.json());
  }

  async function loadAnalytics() {
    const response = await fetch(`${STORE_API}/analytics`);
    if (!response.ok) throw new Error("Could not load analytics");
    setAnalytics(await response.json());
  }

  async function placeOrder(event) {
    event.preventDefault();
    setMessage("");

    try {
      const response = await fetch(`${STORE_API}/orders`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          customer_name: customer,
          product_id: Number(productId),
          quantity: Number(quantity)
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Order failed");
      }

      setMessage(
        `Order #${data.order_id} placed successfully! Total: $${data.total}`
      );

      setCustomer("");
      setProductId("");
      setQuantity(1);

      await loadOrders();
      await loadAnalytics();

    } catch (error) {
      setMessage(error.message);
    }
  }

  async function fulfillOrder(orderId) {
    setMessage("");

    try {
      const response = await fetch(
        `${FULFILLMENT_API}/fulfill/${orderId}`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Fulfillment failed");
      }

      setMessage(`Order #${orderId} fulfilled successfully!`);

      await loadOrders();
      await loadAnalytics();

    } catch (error) {
      setMessage(error.message);
    }
  }

  useEffect(() => {
    async function initialize() {
      try {
        await loadProducts();
        await loadOrders();
        await loadAnalytics();
      } catch (error) {
        setMessage(error.message);
      }
    }

    initialize();
  }, []);

  return (
    <div className="app">
      <header className="header">
        <h1>BEST BUY</h1>
        <p>Technology made simple.</p>

        <nav>
          <button onClick={() => setPage("customer")}>
            Customer
          </button>

          <button onClick={() => setPage("employee")}>
            Employee
          </button>

          <button onClick={() => setPage("manager")}>
            Manager
          </button>
        </nav>
      </header>

      <main>
        {message && (
          <div className="message">
            {message}
          </div>
        )}

        {page === "customer" && (
          <section>
            <h2>Shop Electronics</h2>

            <div className="products">
              {products.map(product => (
                <div className="card" key={product.id}>
                  <h3>{product.name}</h3>

                  <p>
                    ${product.price.toFixed(2)}
                  </p>

                  <button
                    onClick={() => {
                      setProductId(String(product.id));
                      document.getElementById("order-form")
                        ?.scrollIntoView({ behavior: "smooth" });
                    }}
                  >
                    Select product
                  </button>
                </div>
              ))}
            </div>

            <div className="card order-card" id="order-form">
              <h2>Place Your Order</h2>

              <form onSubmit={placeOrder}>
                <label>Customer Name</label>

                <input
                  value={customer}
                  onChange={e => setCustomer(e.target.value)}
                  placeholder="Enter your name"
                  required
                />

                <label>Product</label>

                <select
                  value={productId}
                  onChange={e => setProductId(e.target.value)}
                  required
                >
                  <option value="">Choose a product</option>

                  {products.map(product => (
                    <option
                      key={product.id}
                      value={product.id}
                    >
                      {product.name} - ${product.price}
                    </option>
                  ))}
                </select>

                <label>Quantity</label>

                <input
                  type="number"
                  min="1"
                  max="100"
                  value={quantity}
                  onChange={e => setQuantity(e.target.value)}
                  required
                />

                <button type="submit">
                  Place Order
                </button>
              </form>
            </div>
          </section>
        )}

        {page === "employee" && (
          <section>
            <h2>Employee Fulfillment Portal</h2>

            <button onClick={loadOrders}>
              Refresh Orders
            </button>

            <div className="orders">
              {orders.map(order => (
                <div className="card" key={order.id}>
                  <h3>Order #{order.id}</h3>

                  <p>Customer: {order.customer_name}</p>
                  <p>Product: {order.product_name}</p>
                  <p>Quantity: {order.quantity}</p>
                  <p>Total: ${order.total.toFixed(2)}</p>

                  <p>
                    Status: <strong>{order.status}</strong>
                  </p>

                  {order.status !== "Fulfilled" && (
                    <button
                      onClick={() => fulfillOrder(order.id)}
                    >
                      Fulfill Order
                    </button>
                  )}
                </div>
              ))}

              {orders.length === 0 && (
                <p>No orders yet.</p>
              )}
            </div>
          </section>
        )}

        {page === "manager" && (
          <section>
            <h2>Business Dashboard</h2>

            <button
              onClick={async () => {
                await loadAnalytics();
                await loadOrders();
              }}
            >
              Refresh Dashboard
            </button>

            {analytics && (
              <>
                <div className="stats">
                  <div className="card">
                    <h3>Total Orders</h3>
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

                <h3>Product Performance</h3>

                <table>
                  <thead>
                    <tr>
                      <th>Product</th>
                      <th>Units Sold</th>
                      <th>Revenue</th>
                    </tr>
                  </thead>

                  <tbody>
                    {analytics.products.map((product) => (
                      <tr key={product.product_name}>
                        <td>{product.product_name}</td>
                        <td>{product.units_sold}</td>
                        <td>
                          ${product.revenue.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </>
            )}
          </section>
        )}
      </main>

      <footer>
        <p>Best Buy Cloud-Native Store | CST8916 Final Project</p>
      </footer>
    </div>
  );
}

export default App;