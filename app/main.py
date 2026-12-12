#FastAPI application entry point. It initializes the API, configures CORS for local frontend applications, registers route modules, and provides a root health-check endpoint.
from fastapi import FastAPI#Importing FastAPI.Where:in the main.py editor, on the 1st line.Why: Provides the API framework, routing, middleware support, and HTTP handling.
from fastapi.middleware.cors import CORSMiddleware#Imports FastAPI’s CORS middleware.Where:In main.py editor, below fastapi import.Why: Controls whether browsers allow frontend applications to make requests from different origins.
from app.routes import upload, search#Imports the upload and search route modules.Where:In main.py editor, below CORS import module. Used to register routers with app.include_router().Why: Exposes the upload and search endpoint implementations through the main application.
app = FastAPI(title="AI Document Search (RAG)")#Creates the FastAPI application instance and sets its displayed title.Where:In main.py editor, below import module. All middleware, routes, and configuration attach to this object.Why: This is the central application object used to run and document the API.
# Allow CORS for frontend
origins = ["http://localhost:3000", "http://localhost:5173"]#Defines two allowed frontend origins.Where:In main.py editor, below FASAPI initilization.Passed to allow_origins in CORSMiddleware.Why: Allows React development servers running on ports 3000 and 5173 to call this backend.
app.add_middleware(#Adds middleware to the FastAPI application.Where: On the application object before route registration.Why: Applies request processing rules to every incoming API request.
    CORSMiddleware,#Specifies that browser CORS behavior will be handled by CORSMiddleware.Where:in The first argument to app.add_middleware().Why: Prevents browser cross-origin request restrictions for approved frontend URLs.
    allow_origins=origins,#Supplies the approved origin URLs.Where:in The CORSMiddleware configuration.Why: Restricts browser access to known local frontend applications rather than every website.
    allow_methods=["*"],#Allows all HTTP methods, such as GET, POST, PUT, and DELETE.Where:in The CORS middleware configuration.Why: Lets frontend applications use the API’s complete set of methods.
    allow_headers=["*"]#Allows all request headers.Where:in The CORS middleware configuration.Why: Permits clients to send headers such as Content-Type and Authorization.
)
# Include routes
app.include_router(upload.router, prefix="/upload", tags=["Upload"])#Registers all routes from upload.router.Where:in The /upload path prefix in the FastAPI application.Why: Requests such as /upload/... are routed to upload endpoint implementations; the Upload tag organizes them in API documentation.
app.include_router(search.router, prefix="/search", tags=["Search"])#Registers all routes from search.router.Where:in The /search path prefix.Why: Requests such as /search/... are handled by the search endpoint code and grouped under Search in API documentation.
#app.include_router(ask.router, prefix="/ask", tags=["Ask"])#Registers all routes from ask.router.Where:in The /ask path prefix.Why: Requests such as /ask/... are handled by the ask/question-answering implementation and grouped under Ask in API documentation.
@app.get("/")#Registers an HTTP GET endpoint at the root URL.Where:after including all routes in The main application’s.Why: Provides a simple endpoint for testing that the API is running.
def root():#Defines the Python function that handles requests to /.Where: Directly below the get decorator.Why: Implements the root endpoint’s response logic.
    return {"message": "AI Document Search API Running!"}#Returns a JSON response containing a status message.Where:after function in get method. Sent by the / endpoint.Why: Confirms successful startup and gives API consumers a simple health-check response.
