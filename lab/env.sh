lab_client() { sudo ip netns exec nl-c "$@"; }
lab_router() { sudo ip netns exec nl-r "$@"; }
lab_server() { sudo ip netns exec nl-s "$@"; }
