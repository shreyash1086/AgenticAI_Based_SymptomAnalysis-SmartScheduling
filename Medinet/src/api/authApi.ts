import { http } from "./http";

export interface LoginRequest {
  email: string;
  password: string;
}

export async function login(payload: LoginRequest) {
  const res = await http.post("/auth/login", payload);
  return res.data;
}

export async function signup(payload: LoginRequest) {
  const res = await http.post("/auth/signup", payload);
  return res.data;
}
