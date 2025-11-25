#This code is provided by Hack Club for use in our #accelerate program.
#It is licensed under the MIT License (see LICENSE).
#Feel free to use and modify it as you see fit!

#Remember to install Hackatime, and use it to track your coding time!

#Your goal is to think outside the box. Think about what cool features you could add to this model.

#You have two weeks for this. You must submit your progress by the end of the first week, and your final project by the end of the second week.

import math, threading
from flask import Flask, render_template, jsonify

app = Flask(__name__)

class Projectile:
    def __init__(self, x0: float=50, y0: float=450, angle: float=45,
                 speed: float=500, g: float=500, radius: float=8):
        self.x0 = x0  # Initial x position
        self.y0 = y0  # Initial y position (measured from top, so higher y = lower on screen)
        self.angle = math.radians(angle)  # Launch angle in radians
        self.speed = speed  # Initial speed
        self.g = g  # Gravitational acceleration (pixels/s^2)
        self.radius = radius  # Projectile radius for rendering

        # Calculate initial velocity components
        self.vx0 = speed * math.cos(self.angle)
        self.vy0 = -speed * math.sin(self.angle)  # Negative because up is negative y

        # Current state
        self.t = 0.0  # Time elapsed
        self.x = x0
        self.y = y0
        self.vx = self.vx0
        self.vy = self.vy0
        self.is_flying = True

        # Ground level (bottom of canvas)
        self.ground_level = 550

    def step(self, dt: float=0.016):
        if not self.is_flying:
            return

        self.t += dt

        # Update position using kinematic equations
        self.x = self.x0 + self.vx0 * self.t
        self.y = self.y0 + self.vy0 * self.t + 0.5 * self.g * self.t * self.t

        # Update velocity
        self.vx = self.vx0
        self.vy = self.vy0 + self.g * self.t

        # Check if projectile hit the ground or went off screen
        if self.y >= self.ground_level or self.x > 1000 or self.x < 0:
            self.is_flying = False

    def reset(self):
        self.t = 0.0
        self.x = self.x0
        self.y = self.y0
        self.vx = self.vx0
        self.vy = self.vy0
        self.is_flying = True

    def get_state(self):
        return {
            'x': self.x,
            'y': self.y,
            'vx': self.vx,
            'vy': self.vy,
            'is_flying': self.is_flying,
            'radius': self.radius
        }

# Create simulation instance
projectile = Projectile()

def run_simulation():
    while True:
        projectile.step()
        # Auto-reset when projectile stops flying
        if not projectile.is_flying:
            threading.Event().wait(1.0)  # Wait 1 second before resetting
            projectile.reset()
        threading.Event().wait(0.016)  # ~60 FPS

# Start simulation in background thread
threading.Thread(target=run_simulation, daemon=True).start()

# route to the simulation page
@app.route('/')
def index():
    return render_template('index.html',
                         x0=projectile.x0,
                         y0=projectile.y0,
                         ground_level=projectile.ground_level)

# route to get projectile state
@app.route('/state')
def state():
    return jsonify(projectile.get_state())
