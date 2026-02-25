#!/bin/bash
# Complete test workflow script

echo "=========================================="
echo "NETATRON BOT - COMPLETE TEST WORKFLOW"
echo "=========================================="
echo ""

# Step 1: Setup database
echo "STEP 1: Setting up database..."
python scripts/setup_db.py
if [ $? -ne 0 ]; then
    echo "ERROR: Database setup failed"
    exit 1
fi
echo ""

# Step 2: Start backend in background
echo "STEP 2: Starting backend server..."
python scripts/start_backend.py &
BACKEND_PID=$!
echo "Backend started with PID: $BACKEND_PID"
echo "Waiting for server to be ready..."
sleep 5
echo ""

# Step 3: Run tests
echo "STEP 3: Running product addition tests..."
python scripts/test_add_product.py
TEST_RESULT=$?
echo ""

# Step 4: Stop backend
echo "STEP 4: Stopping backend server..."
kill $BACKEND_PID 2>/dev/null
echo "Backend stopped"
echo ""

if [ $TEST_RESULT -eq 0 ]; then
    echo "✓ All tests completed successfully!"
    exit 0
else
    echo "✗ Tests failed"
    exit 1
fi
