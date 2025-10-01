import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Chip,
  CircularProgress,
} from '@mui/material';
import {
  Payment,
  Lightbulb,
  Build,
  Message,
  TrendingUp,
  TrendingDown,
} from '@mui/icons-material';
import { paymentService } from '../services/paymentService';
import { useNotification } from '../contexts/NotificationContext';

function Dashboard() {
  const [balanceInfo, setBalanceInfo] = useState([]);
  const [recentPayments, setRecentPayments] = useState([]);
  const [loading, setLoading] = useState(true);
  const { showNotification } = useNotification();

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [balanceData, paymentsData] = await Promise.all([
          paymentService.getBalance(),
          paymentService.getPayments(1, 5),
        ]);

        setBalanceInfo(balanceData.balance_info || []);
        setRecentPayments(paymentsData.payments || []);
      } catch (error) {
        showNotification('Failed to load dashboard data', 'error');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, [showNotification]);

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'pending':
        return 'warning';
      case 'failed':
        return 'error';
      default:
        return 'default';
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>

      {/* Balance Overview */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {balanceInfo.map((unit) => (
          <Grid item xs={12} md={6} lg={4} key={unit.unit_id}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Unit {unit.unit_number}
                </Typography>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                  <Typography variant="body2" color="text.secondary">
                    Rent Amount:
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {formatCurrency(unit.rent_amount)}
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                  <Typography variant="body2" color="text.secondary">
                    Total Paid:
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {formatCurrency(unit.total_paid)}
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                  <Typography variant="body2" color="text.secondary">
                    Balance:
                  </Typography>
                  <Typography
                    variant="body2"
                    fontWeight="bold"
                    color={unit.balance >= 0 ? 'success.main' : 'error.main'}
                  >
                    {formatCurrency(unit.balance)}
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Quick Actions */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ cursor: 'pointer', '&:hover': { elevation: 8 } }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Payment sx={{ fontSize: 40, color: 'primary.main', mb: 1 }} />
              <Typography variant="h6">Make Payment</Typography>
              <Typography variant="body2" color="text.secondary">
                Pay rent or utilities
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ cursor: 'pointer', '&:hover': { elevation: 8 } }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Lightbulb sx={{ fontSize: 40, color: 'warning.main', mb: 1 }} />
              <Typography variant="h6">Utilities</Typography>
              <Typography variant="body2" color="text.secondary">
                View usage & bills
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ cursor: 'pointer', '&:hover': { elevation: 8 } }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Build sx={{ fontSize: 40, color: 'info.main', mb: 1 }} />
              <Typography variant="h6">Maintenance</Typography>
              <Typography variant="body2" color="text.secondary">
                Request repairs
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card sx={{ cursor: 'pointer', '&:hover': { elevation: 8 } }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Message sx={{ fontSize: 40, color: 'success.main', mb: 1 }} />
              <Typography variant="h6">Messages</Typography>
              <Typography variant="body2" color="text.secondary">
                Contact landlord
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Recent Payments */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Recent Payments
          </Typography>
          {recentPayments.length > 0 ? (
            <List>
              {recentPayments.map((payment) => (
                <ListItem key={payment.id} divider>
                  <ListItemIcon>
                    <Payment color="primary" />
                  </ListItemIcon>
                  <ListItemText
                    primary={`${payment.payment_type} - ${formatCurrency(payment.amount)}`}
                    secondary={`Due: ${new Date(payment.due_date).toLocaleDateString()}`}
                  />
                  <Chip
                    label={payment.status}
                    color={getStatusColor(payment.status)}
                    size="small"
                  />
                </ListItem>
              ))}
            </List>
          ) : (
            <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', py: 2 }}>
              No recent payments
            </Typography>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}

export default Dashboard; 