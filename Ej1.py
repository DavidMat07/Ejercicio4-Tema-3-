# Programa barco

class Barco:
    def __init__(self, nombre, velocidad, rumbo, numeroMunicion, posicionX, posicionY):
        self.nombre = nombre
        self.velocidad = velocidad      # entre 0 y 20
        self.rumbo = rumbo              # entre 1 y 359 grados
        self.numeroMunicion = numeroMunicion
        self.posicionX = posicionX
        self.posicionY = posicionY

    def __str__(self):
        """Muestra la información del barco."""
        return (f"Barco: {self.nombre}\n"
                f"Posición: X={self.posicionX}, Y={self.posicionY}\n"
                f"Velocidad: {self.velocidad} km/h\n"
                f"Rumbo: {self.rumbo}°\n"
                f"Munición: {self.numeroMunicion}\n")

    def disparar(self):
        """Dispara un misil si tiene munición."""
        if self.numeroMunicion > 0:
            self.numeroMunicion -= 1
            print(f"{self.nombre} ha disparado. Misiles restantes: {self.numeroMunicion}")
        else:
            print(f"{self.nombre} no puede disparar: no le quedan misiles.")

    def setVelocidad(self, nueva_velocidad):
        """Cambia la velocidad (entre 0 y 20 km/h)."""
        if 0 <= nueva_velocidad <= 20:
            self.velocidad = nueva_velocidad
            print(f"{self.nombre} ahora va a {self.velocidad} km/h.")
        else:
            print("Error: la velocidad debe estar entre 0 y 20 km/h.")

    def setRumbo(self, nuevo_rumbo):
        """Cambia el rumbo (entre 1 y 359 grados)."""
        if 1 <= nuevo_rumbo <= 359:
            self.rumbo = nuevo_rumbo
            print(f"{self.nombre} cambió su rumbo a {self.rumbo}°.")
        else:
            print("Error: el rumbo debe estar entre 1 y 359 grados.")


# Programa principal
if __name__ == "__main__":
    # Crea tres barcos con valores iniciales
    b1 = Barco("La Inmaculada", 10, 90, 5, 12, 6)
    b2 = Barco("Santa Catalina", 5, 180, 3, 10, 4)
    b3 = Barco("Santa María", 8, 270, 4, 6, 2)

    # Muestra su información inicial
    print(b1)
    print(b2)
    print(b3)

    # Prueba de métodos
    print("== Prueba con el primer barco ==")
    b1.disparar()
    b1.setVelocidad(15)
    b1.setRumbo(200)
    print("\nDespués de los cambios:")
    print(b1)

    print("== Prueba con el segundo barco ==")
    b2.disparar()
    b2.setVelocidad(17)
    b2.setRumbo(260)
    print("\nDespués de los cambios:")
    print(b2)

    print("== Prueba con el primer barco ==")
    b3.disparar()
    b3.setVelocidad(19)
    b3.setRumbo(300)
    print("\nDespués de los cambios:")
    print(b3)
   

