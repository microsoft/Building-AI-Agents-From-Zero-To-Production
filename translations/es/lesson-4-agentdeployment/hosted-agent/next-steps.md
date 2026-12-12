# Después de la implementación

Comprueba que la versión de tu agente esté **activa** en el portal de Foundry antes de iniciar el
[backend de ChatKit de la lección 4](../README.md#3-start-the-chatkit-backend). Crear una versión inicia
el aprovisionamiento; no hay un `start` comando.

La ruta recomendada `azd` implementa código en un **existente** proyecto. Opcionalmente, `infra/`
los archivos Bicep solo aprovisionan un registro y un grupo de recursos; en cambio, **no** crean un proyecto de Foundry, asignan permisos del registro ni implementan el código del agente. No se utilizan en
el proyecto, no asignan permisos del registro ni implementan el código del agente. No se utilizan en `azure.yaml`.

Cuando hayas terminado, elimina las versiones del agente de entrenamiento y cualquier imagen que hayas creado. Elimina un grupo de recursos
solo si estaba dedicado a este ejercicio. No elimines un proyecto compartido de Foundry, una implementación de modelo
ni un almacén vectorial de empleados.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->