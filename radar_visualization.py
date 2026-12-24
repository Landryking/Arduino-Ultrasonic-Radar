import serial
import time
import re
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np

arduino = serial.Serial('COM3', 9600, timeout=0.1)
time.sleep(2)

print("Radar connected with Arduino !")

MAX_RANGE = 100
MEMORY_TIME = 3

fig = plt.figure(figsize=(9, 6))
ax = fig.add_subplot(111, projection='polar')

ax.set_theta_zero_location("E")
ax.set_thetamin(0)
ax.set_thetamax(180)
ax.set_ylim(0, MAX_RANGE)

ax.bar(np.pi / 2, 20, width=np.pi, bottom=0, color='red', alpha=0.15, edgecolor='none')
ax.bar(np.pi / 2, 30, width=np.pi, bottom=20, color='orange', alpha=0.15, edgecolor='none')
ax.bar(np.pi / 2, MAX_RANGE - 50, width=np.pi, bottom=50, color='green', alpha=0.15, edgecolor='none')

ax.set_title("ULTRASONIC RADAR", pad=20)
ax.set_rlabel_position(90)


beam, = ax.plot([], [], linewidth=2)
targets = ax.scatter([], [], color='red', s=35, label='Detected obstacles')

status = ax.text(
    0.5, 0.05, "Waiting for data...", transform=ax.transAxes, ha='center') 

obstacle_count = ax.text(0.5, 0.10, "Detected points: 0",
                         transform=ax.transAxes,
                         ha='center',
                         fontsize=11,
                         color='black')

nearest_obstacle = ax.text(0.5, 0.15, "Closest obstacle: --",
                           transform=ax.transAxes,
                           ha='center',
                           fontsize=11,
                           color='black')

ax.legend(loc='upper right')

detected_points = []

def update(frame):
    global detected_points

    while arduino.in_waiting > 0:
        data = arduino.readline().decode('utf-8', errors='ignore').strip()

        angle_match = re.search(r'Angle:\s*(\d+)', data)
        distance_match = re.search(r'Distance:\s*(\d+(?:\.\d+)?)', data)
        
        if angle_match:
            angle = int(angle_match.group(1))
            theta = np.radians(angle)

            beam.set_data([theta, theta], [0, MAX_RANGE])

            if distance_match:
                distance = float(distance_match.group(1))

                if 0 < distance <= MAX_RANGE:
                    detected_points.append((theta, distance, time.time()))

                    if distance <= 20:
                        status.set_text(f"DANGER! Obstacle at {distance:.1f} cm")
                        status.set_color("red")

                    elif distance <= 50:
                        status.set_text(f"WARNING! Obstacle at {distance:.1f} cm")
                        status.set_color("orange")

                    else:
                        status.set_text(f"SAFE! Obstacle at {distance:.1f} cm")
                        status.set_color("green")

                else:
                    status.set_text("Out of range")
        else:
            status.set_text("No echo")

    current_time =time.time()

    detected_points = [point for point in detected_points if current_time - point[2] <= MEMORY_TIME]

    obstacle_count.set_text(f"Detected points: {len(detected_points)}")

    if detected_points:
        closest_distance = min(point[1] for point in detected_points)

        nearest_obstacle.set_text(f"Closest obstacle: {closest_distance:.1f} cm")
    else:
        nearest_obstacle.set_text("Closest obstacle: --")

    if detected_points:
        positions = np.array([(point[0], point[1]) for point in detected_points])

        point_colors = []

        for point in detected_points:
            distance = point[1]

            if distance <= 20:
                point_colors.append("red")
            elif distance <= 50:
                point_colors.append("orange")
            else:
                point_colors.append("green")  

                
        targets.set_offsets(positions)
        targets.set_facecolors(point_colors)

    else:
         targets.set_offsets(np.empty((0, 2)))
         targets.set_facecolors([])          
                  

    
    
       
    return beam, targets, status 

ani = animation.FuncAnimation(fig, update, interval=50, blit=False, cache_frame_data=False)

try:
    plt.show()
finally:
    arduino.close()

