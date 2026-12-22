from flask import Flask

app = Flask(__name__)

@app.route('/welcome')
def startup():
    return '<Center><Big> This is flask startup page </big></center><hr>'

if __name__ == "__main__":
    app.run(debug=True)