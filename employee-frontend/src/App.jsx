
import { useEffect, useState } from "react";
import "./App.css";

const STORE_API = import.meta.env.VITE_STORE_API_URL;
const FULFILLMENT_API = import.meta.env.VITE_FULFILLMENT_API_URL;

function App() {
  const [orders, setOrders] = useState([]);
  const [message, setMessage] = useState("");

  async function loadOrders() {
    try {
      const response = await fetch(`${STORE_API}/orders`);

      if (!response.ok) {
        throw new Error("Could not load orders");
      }

      setOrders(await response.json());

    } catch (error) {
      setMessage(error.message);
    }
  }

  async function fulfillOrder(id) {
  setMessage("");

  try {
    const response = await fetch(
      `${FULFILLMENT_API}/fulfill/${id}`,
      { method: "POST" }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Fulfillment failed");
    }

    setMessage(`Order #${id} submitted for fulfillment. Click Refresh to check its status.`);

    await loadOrders();

  } catch (error) {
    setMessage(error.message);
  }
}

  useEffect(() => {
    loadOrders();
  }, []);

  return (
    <div className="app">

      <header>
        <h1>BEST BUY</h1>
        <p>Employee Fulfillment Portal</p>
      </header>

      <main>
        <div className="heading">
          <h2>Customer Orders</h2>

          <button onClick={loadOrders}>
            Refresh Orders
          </button>
        </div>

        {message && <div className="message">{message}</div>}

        {orders.length === 0 && <p>No orders found.</p>}

        <div className="orders">

          {orders.map(order => (
            <div className="card" key={order.id}>

              <h3>Order #{order.id}</h3>

              <p>Customer: {order.customer_name}</p>

              <h4>Products</h4>

              {order.items.map(item => (
                <div key={item.id} className="item">
                  <span>{item.product_name}</span>
                  <span>Qty: {item.quantity}</span>
                  <span>${item.subtotal.toFixed(2)}</span>
                </div>
              ))}

              <h3>Total: ${order.total.toFixed(2)}</h3>

              <p>
                Status: <strong>{order.status}</strong>
              </p>

              {order.status === "Pending" && (
                <button onClick={() => fulfillOrder(order.id)}>
                  Fulfill Order
                </button>
              )}

              {order.status === "Fulfilled" && (
                <span className="fulfilled">
                  Order Completed
                </span>
              )}

            </div>
          ))}

        </div>
      </main>

    </div>
  );
}

export default App;
