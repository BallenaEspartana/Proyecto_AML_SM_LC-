# Proyecto_AML_SM_LC

Proyecto semestral de Machine Learning y Deep Learning: detección de lavado de activos (AML) con Random Forest y MLP en Keras, simulación de ataque por *smurfing* (Lavador), reentrenamiento adversario y medición de tiempos de inferencia.

## Contenido del repositorio
- `Proyecto_AML_Adversario_SM_LC.ipynb`: notebook principal listo para ejecutar en Google Colab.
- `LI-Medium_Trans_sub.csv`: subconjunto con contexto de transacciones (145.278 filas, 0,98% lavado) extraído de IBM AML `LI-Medium`.
- `LI-Medium_accounts_sub.csv`: cuentas y entidades asociadas al subconjunto (13.647 cuentas).
- `subsample_aml.py`: script en Python estándar usado para generar el subconjunto desde los CSV originales de ~3 GB.

## Cómo ejecutar en Google Colab
1. Abre `Proyecto_AML_Adversario_SM_LC.ipynb` en Google Colab.
2. En la celda de descarga de la Sección 2, reemplaza `TU_USUARIO` por tu usuario de GitHub (o pega links públicos de Drive).
3. Ejecuta **Entorno de ejecución → Ejecutar todas**.
