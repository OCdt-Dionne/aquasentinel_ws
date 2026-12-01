# aquasentinel_ws
AquaSentinel Project

## SETUP
1. Clone this repo, 'mkdir -p src' if needed
2. LiDAR driver (not in this repo): 'vcs import --recursive src < aquasentinel.repos'
   On the RMC network, Git downloads stall. Use a hotspot, or download ZIPs of rslidar_sdk
   and rs_driver, put rslidar_sdk in src/ and rs_driver in src/rslidar_sdk/src/rs_driver.
3. 'sudo apt install libpcap-dev libyaml-cpp-dev'
4. 'rosdep install --from-paths src --ignore-src -r -y'
5.  colcon build --symlink-install'
   
