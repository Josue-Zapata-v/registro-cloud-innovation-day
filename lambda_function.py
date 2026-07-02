import json
import boto3
from datetime import datetime

# Conexión con DynamoDB
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("EstudiantesEvento")


def response(status_code, body):
    """
    Función auxiliar para devolver respuestas HTTP en formato JSON.
    """
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type"
        },
        "body": json.dumps(body, ensure_ascii=False)
    }


def lambda_handler(event, context):
    """
    Función principal ejecutada por AWS Lambda.
    Recibe solicitudes desde API Gateway y realiza operaciones CRUD en DynamoDB.
    """

    print("EVENTO RECIBIDO:")
    print(json.dumps(event))

    try:
        # Compatible con HTTP API y REST API
        method = event.get("requestContext", {}).get("http", {}).get("method")
        path = event.get("requestContext", {}).get("http", {}).get("path")

        # Si viene desde REST API, puede venir con estas claves
        if method is None:
            method = event.get("httpMethod")

        if path is None:
            path = event.get("path", "")

        path_parameters = event.get("pathParameters") or {}

        # Manejo de preflight CORS
        if method == "OPTIONS":
            return response(200, {"mensaje": "CORS habilitado"})

        # POST /estudiantes
        if method == "POST" and path.endswith("/estudiantes"):
            body = json.loads(event.get("body") or "{}")

            required_fields = [
                "id",
                "nombres",
                "apellidos",
                "correo",
                "carrera",
                "ciclo",
                "fechaRegistro"
            ]

            for field in required_fields:
                if field not in body or body[field] == "":
                    return response(400, {
                        "mensaje": f"El campo {field} es obligatorio"
                    })

            estudiante = {
                "id": body["id"],
                "nombres": body["nombres"],
                "apellidos": body["apellidos"],
                "correo": body["correo"],
                "carrera": body["carrera"],
                "ciclo": str(body["ciclo"]),
                "fechaRegistro": body["fechaRegistro"]
            }

            table.put_item(Item=estudiante)

            return response(201, {
                "mensaje": "Estudiante registrado correctamente",
                "id": estudiante["id"]
            })

        # GET /estudiantes
        elif method == "GET" and path.endswith("/estudiantes"):
            result = table.scan()
            estudiantes = result.get("Items", [])

            return response(200, estudiantes)

        # GET /estudiantes/{id}
        elif method == "GET" and "id" in path_parameters:
            estudiante_id = path_parameters["id"]

            result = table.get_item(
                Key={
                    "id": estudiante_id
                }
            )

            estudiante = result.get("Item")

            if not estudiante:
                return response(404, {
                    "mensaje": "No se encontró el estudiante solicitado"
                })

            return response(200, estudiante)

        # DELETE /estudiantes/{id}
        elif method == "DELETE" and "id" in path_parameters:
            estudiante_id = path_parameters["id"]

            result = table.get_item(
                Key={
                    "id": estudiante_id
                }
            )

            if "Item" not in result:
                return response(404, {
                    "mensaje": "No se encontró el estudiante solicitado"
                })

            table.delete_item(
                Key={
                    "id": estudiante_id
                }
            )

            return response(200, {
                "mensaje": "Estudiante eliminado correctamente",
                "id": estudiante_id
            })

        else:
            return response(404, {
                "mensaje": "Ruta o método no permitido"
            })

    except Exception as e:
        print("ERROR:")
        print(str(e))

        return response(500, {
            "mensaje": "Error interno del servidor",
            "error": str(e)
        })