from flask import Flask, Config, render_template, request, jsonify
from controllers.controller import Controller

class ErrorsController(Controller):
    __app: Flask

    def __init__(self, cfg: Config, app: Flask):
        self._model = None
        self._blueprint = None
        self.__app = app
        super().__init__(cfg)
    
    def add_routes(self):
        # These are some common errors for which it (currently) makes sense to have pages, others can be added as needed
        self.__app.register_error_handler(403, self.vf_403_forbidden) #Forbidden
        self.__app.register_error_handler(404, self.vf_404_not_found) #Not Found
        self.__app.register_error_handler(500, self.vf_500_ise) #Internal Server Error (ISE)

    def vf_403_forbidden(self, error):
        """The view function to handle rendering for 403 forbidden errors"""
        if not isinstance(error.description, dict):
            error.description = {}
        error.description['code'] = 403
        if self._is_browser_request(request):
            return render_template("errors/403.html", data=error.description)
        return jsonify({"error": u"U heeft geen toegang tot de %s pagina" % error.description['page'], "code": 403})

    def vf_404_not_found(self, error):
        """The view function to handle rendering for 404 not found errors"""
        if not isinstance(error.description, dict):
            error.description = {}
        error.description['code'] = 404
        error.description['address'] = request.path
        if self._is_browser_request(request):
            return render_template("errors/404.html", data=error.description)
        return jsonify({"error": u"De server kon de verzochte pagina op %s niet vinden" % error.description['address'], "code": 404})
        
    def vf_500_ise(self, error):
        """"The view function to handle rendering for 500 internal server errors"""
        if not isinstance(error.description, dict):
            error.description = {}
        error.description['code'] = 500
        if self._is_browser_request(request):
            return render_template("errors/500.html", data=error.description)
        return jsonify({"error": "Tijdens het verwerken van het verzoek is een fout opgetreden", "code": 500})
        