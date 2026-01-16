import { http } from "./http";

export const fetchVerifiedRecords = async () => {
  return http.get("/verified-medical-records");
};
