// Capacitor: empaqueta la app web (dist/) como APK de Android. Aún no se arma la APK: falta instalar
// el SDK de Android y Java (se decide cuando la v2 funcione). Esto deja el nombre e identificador listos.
import type { CapacitorConfig } from "@capacitor/cli";

const config: CapacitorConfig = {
  appId: "io.github.matenilg.fornnido", // identificador único de la app en Android (no se cambia después)
  appName: "Fornnido",
  webDir: "dist",
};

export default config;
