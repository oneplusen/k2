/**
 * TypeScript API-клієнт для модуля обліку замовлень.
 * Демонструє типобезпечну інтеграцію з backend REST API.
 */

export interface Client {
  id: number;
  name: string;
  email: string | null;
  created_at: string;
}

export interface Product {
  id: number;
  name: string;
  price: number;
  description: string | null;
  created_at: string;
}

export interface OrderItem {
  id: number;
  product_id: number;
  product_name: string | null;
  quantity: number;
  unit_price: number;
  line_total: number;
}

export interface Order {
  id: number;
  client_id: number;
  client_name: string | null;
  total_amount: number;
  items: OrderItem[];
  created_at: string;
}

export interface CreateClientPayload {
  name: string;
  email?: string | null;
}

export interface CreateProductPayload {
  name: string;
  price: number;
  description?: string | null;
}

export interface CreateOrderItemPayload {
  product_id: number;
  quantity: number;
}

export interface CreateOrderPayload {
  client_id: number;
  items: CreateOrderItemPayload[];
}

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public details?: unknown,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export class OrdersApiClient {
  constructor(private readonly baseUrl: string = "/api") {}

  private async request<T>(path: string, init?: RequestInit): Promise<T> {
    const response = await fetch(`${this.baseUrl}${path}`, {
      headers: { "Content-Type": "application/json" },
      ...init,
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new ApiError(
        (data as { error?: string }).error ?? "Request failed",
        response.status,
        (data as { details?: unknown }).details,
      );
    }

    return data as T;
  }

  createClient(payload: CreateClientPayload): Promise<Client> {
    return this.request<Client>("/clients", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listClients(): Promise<Client[]> {
    return this.request<Client[]>("/clients");
  }

  createProduct(payload: CreateProductPayload): Promise<Product> {
    return this.request<Product>("/products", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listProducts(): Promise<Product[]> {
    return this.request<Product[]>("/products");
  }

  createOrder(payload: CreateOrderPayload): Promise<Order> {
    return this.request<Order>("/orders", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getOrdersByClient(clientId: number): Promise<Order[]> {
    return this.request<Order[]>(`/clients/${clientId}/orders`);
  }
}

/** Приклад використання */
export async function createOrderExample(api: OrdersApiClient): Promise<Order> {
  const client = await api.createClient({ name: "ТОВ «Приклад»", email: "info@example.com" });
  const product = await api.createProduct({ name: "Консультація", price: 1500 });

  return api.createOrder({
    client_id: client.id,
    items: [{ product_id: product.id, quantity: 2 }],
  });
}
