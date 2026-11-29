# Esperanza de Vida en el Mundo (OMS · 2000–2015) — Dashboard Interactiva

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)]([https://dashboard-oms-vida-203008069.streamlit.app/])

## Descripción del proyecto
Este proyecto presenta un dashboard interactivo desarrollado en **Streamlit** a partir del Análisis Exploratorio de Datos (EDA) realizado en la Tarea 3 del curso *Programación para el análisis de datos* (203008069) sobre el dataset *Life Expectancy (WHO)* de la Organización Mundial de la Salud.

El propósito del dashboard es transformar los hallazgos técnicos del EDA en una herramienta visual e interactiva para audiencias no técnicas —como tomadores de decisiones, gestores o profesionales de otras áreas—, permitiendo explorar cómo varía la esperanza de vida según el nivel de desarrollo, el periodo de tiempo y los rangos de edad esperados.

A través de filtros dinámicos, indicadores clave, gráficos actualizables y una sección de validación estadística explicada en lenguaje cotidiano, la aplicación facilita la lectura de patrones globales y brechas estructurales sin exigir conocimientos avanzados de estadística o programación.

## Captura de pantalla del dashboard
![Vista general del dashboard en Streamlit](captura_dashboard.png)

## Enlace al dashboard publicado
* **Streamlit Community Cloud:** `https://dashboard-oms-vida-203008069.streamlit.app/`

## Hallazgos principales del EDA
* La esperanza de vida global en el conjunto analizado tiene un promedio de **69.22 años** (mediana de **72.10 años** y desviación estándar de **9.52 años**).
* Entre **2000 y 2015**, el promedio mundial de esperanza de vida aumentó de **66.75** a **71.62 años**.
* Existe una diferencia marcada entre países *Developed* (**79.20 años** en promedio) y *Developing* (**67.11 años** en promedio), cercana a **12.09 años**.
* La escolaridad promedio (`Schooling`) muestra una relación positiva con la esperanza de vida, mientras que la mortalidad adulta (`Adult Mortality`) se asocia de forma inversa.
* Los resultados reflejan asociaciones observacionales útiles para orientar prioridades en salud y educación, complementándolas con análisis locales.

## Instrucciones de instalación y ejecución local
1. Clona o descarga este repositorio en tu equipo:
   ```bash
   git clone https://github.com/carlosaps00/tarea4.git
cd tarea4

## Autoría y datos del curso
Estudiante: Carlos Alberto Peña Salas

Curso: Programación para el análisis de datos (203008069) — Grupo 36

Universidad: Universidad Nacional Abierta y a Distancia (UNAD) — ECBTI

Fecha: 28/11/2026