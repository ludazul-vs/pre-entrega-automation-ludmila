"""
Proyecto de Automatización - SauceDemo
Alumno: Ludmila Azul Vallejos
Curso: Testing Automation
"""
#importaciones de librerias

import pytest   #herramientas para hacer los test
from selenium import webdriver      #trae selenium para controlar el navegador
from selenium.webdriver.common.by import By        #trae la forma de buscar los elementos (por ID, clase, etc.)
from selenium.webdriver.support.ui import WebDriverWait              #trae esperas inteligentes (espera a que aparezca algo)
from selenium.webdriver.support import expected_conditions as EC    #trae condiciones (por ej que un elemento este visible)
from selenium.webdriver.chrome.service import Service               #trae la configuracion del servicio de chrome 
from webdriver_manager.chrome import ChromeDriverManager  #manejador de chromedrive

# FUNCIONES AUXILIARES

def iniciar_navegador():
    """Abre el navegador Chrome y lo maximiza"""
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)
    driver.maximize_window()
    return driver

def hacer_login(driver):
    """Hace login en SauceDemo con usuario estándar"""
    driver.get("https://www.saucedemo.com/")
    
    # Esperar a que cargue la página
    wait = WebDriverWait(driver, 10)
    wait.until(EC.presence_of_element_located((By.ID, "user-name")))
    
    # Escribir usuario y contraseña
    driver.find_element(By.ID, "user-name").send_keys("standard_user")
    driver.find_element(By.ID, "password").send_keys("secret_sauce")
    
    # Hacer clic en el botón de login
    driver.find_element(By.ID, "login-button").click()

def tomar_captura(driver, nombre_test):
    """Guarda una captura de pantalla si el test falla"""
    driver.save_screenshot(f"reports/{nombre_test}_fallo.png")

# TESTS 

class TestSauceDemo:
    
    @pytest.fixture
    def driver(self):
        """Configuración: abre y cierra el navegador para cada test"""
        navegador = iniciar_navegador()
        yield navegador
        navegador.quit()
    
    # CONSIGNA 1: Login exitoso
    def test_01_login_exitoso(self, driver):
        """Verifica que se pueda iniciar sesión correctamente"""
        try:
            hacer_login(driver)
            
            # Validaciones que pide la consigna
            assert "inventory.html" in driver.current_url, "No redirigió a inventario"
            assert "Products" in driver.page_source, "No se ve 'Products'"
            assert "Swag Labs" in driver.page_source, "No se ve 'Swag Labs'"
            
            print("✅ Login exitoso - OK")
            
        except Exception as e:
            tomar_captura(driver, "test_login")
            pytest.fail(f"Falló login: {e}")
    
    # CONSIGNA 2: Verificar catálogo
    def test_02_verificar_catalogo(self, driver):
        """Verifica que el catálogo de productos funcione correctamente"""
        try:
            hacer_login(driver)
            
            # Esperar a que carguen los productos
            wait = WebDriverWait(driver, 10)
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "inventory_item")))
            
            # Verificar título
            titulo = driver.find_element(By.CLASS_NAME, "title").text
            assert titulo == "Products", f"El título es '{titulo}', debería ser 'Products'"
            
            # Verificar que hay productos
            productos = driver.find_elements(By.CLASS_NAME, "inventory_item")
            assert len(productos) > 0, "No hay productos en la página"
            
            # Mostrar nombre y precio del primer producto
            primer_producto = productos[0]
            nombre = primer_producto.find_element(By.CLASS_NAME, "inventory_item_name").text
            precio = primer_producto.find_element(By.CLASS_NAME, "inventory_item_price").text
            
            print(f"📦 Primer producto: {nombre} - {precio}")
            
            print("✅ Catálogo verificado - OK")
            
        except Exception as e:
            tomar_captura(driver, "test_catalogo")
            pytest.fail(f"Falló verificación de catálogo: {e}")
    
    # CONSIGNA 3: Agregar producto al carrito
    def test_03_agregar_al_carrito(self, driver):
        """Agrega un producto al carrito y verifica que esté allí"""
        try:
            hacer_login(driver)
            
            # Esperar productos
            wait = WebDriverWait(driver, 10)
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "inventory_item")))
            
            # Obtener nombre del producto antes de agregar
            primer_producto = driver.find_elements(By.CLASS_NAME, "inventory_item")[0]
            nombre_producto = primer_producto.find_element(By.CLASS_NAME, "inventory_item_name").text
            
            # Agregar al carrito
            boton_agregar = primer_producto.find_element(By.CLASS_NAME, "btn_inventory")
            boton_agregar.click()
            
            # Verificar que el contador del carrito sea 1
            contador = driver.find_element(By.CLASS_NAME, "shopping_cart_badge").text
            assert contador == "1", f"El contador es {contador}, debería ser 1"
            
            # Ir al carrito
            driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
            
            # Verificar que el producto está en el carrito
            wait.until(EC.presence_of_element_located((By.CLASS_NAME, "cart_item")))
            producto_carrito = driver.find_element(By.CLASS_NAME, "inventory_item_name").text
            assert producto_carrito == nombre_producto, f"En carrito está '{producto_carrito}', debería ser '{nombre_producto}'"
            
            print(f"✅ Producto '{nombre_producto}' agregado al carrito - OK")
            
        except Exception as e:
            tomar_captura(driver, "test_carrito")
            pytest.fail(f"Falló prueba de carrito: {e}")